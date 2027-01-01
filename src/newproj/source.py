"""The template source: a cached clone of the template repository, used at the CLI's tag (spec section 20)."""

from __future__ import annotations

import os
import sys
import tempfile
import time
from collections.abc import Iterator
from contextlib import contextmanager
from importlib.metadata import version
from pathlib import Path, PureWindowsPath

import copier
from plumbum import local  # Copier's own dependency, which runs its Git commands

from newproj.tools import run

# docs/DECISIONS.md, D-001.
TEMPLATE_URL = "https://github.com/peejerator/newproj.git"
FETCH_TIMEOUT = 300
ANSWERS = ".copier-answers.yml"
MAINTENANCE_WAIT = 120


class SourceError(Exception):
    """The template cannot be provided at the required tag."""


def tag() -> str:
    return f"v{version('newproj')}"


def cache_dir() -> Path:
    """The per-user cache directory for newproj."""
    home = Path.home()
    if sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA")
        return (Path(base) if base else home / "AppData" / "Local") / "newproj" / "Cache"
    if sys.platform == "darwin":
        return home / "Library" / "Caches" / "newproj"
    base = os.environ.get("XDG_CACHE_HOME")
    return (Path(base) if base else home / ".cache") / "newproj"


def has_tag(clone: Path, name: str) -> bool:
    return run("git", "rev-parse", "--verify", "--quiet", f"refs/tags/{name}^{{commit}}", cwd=clone).ok


def template_clone(name: str) -> Path:
    """A bare clone of the template repository that contains tag `name`.

    Fetches only when the tag is missing, so it works offline once the cache has the tag.
    """
    clone = cache_dir() / "template.git"
    if not (clone / "HEAD").is_file():
        clone.parent.mkdir(parents=True, exist_ok=True)
        result = run("git", "clone", "--quiet", "--bare", TEMPLATE_URL, str(clone), timeout=FETCH_TIMEOUT)
        if not result.ok:
            raise SourceError(
                f"could not clone the template repository {TEMPLATE_URL} into {clone}:\n  {result.err}\n"
                "Check the network connection and the Git credentials (newproj doctor), then try again."
            )
    if has_tag(clone, name):
        return clone
    result = run("git", "fetch", "--quiet", "--tags", "--force", TEMPLATE_URL,
                 "+refs/heads/*:refs/heads/*", cwd=clone, timeout=FETCH_TIMEOUT)
    if has_tag(clone, name):
        return clone
    reason = f"fetching failed:\n  {result.err}" if not result.ok else "the repository has no such tag"
    raise SourceError(
        f"the template tag {name} is not in the cached clone {clone}, and {reason}\n"
        f"newproj {name[1:]} renders the template only at its own tag (spec section 20). "
        f"Install a released version (uv tool install git+{TEMPLATE_URL.removesuffix('.git')}@<tag>), "
        "or try again once the network is available."
    )


def wait_for_maintenance(repo: Path, timeout: float = MAINTENANCE_WAIT) -> None:
    """Wait while Git maintenance or gc runs in `repo`, for at most `timeout` seconds.

    A commit or fetch can start background maintenance that repacks and deletes loose
    objects. Copier clones a local template by copying `objects/` file by file, so a
    concurrent repack makes the clone fail (issue #35). A crashed run can leave its lock
    behind, so the wait is bounded and a non-repository is not waited for.
    """
    locks = []
    for name in ("objects/maintenance.lock", "gc.pid"):
        result = run("git", "rev-parse", "--git-path", name, cwd=repo)
        if result.ok and result.out:
            locks.append(repo / result.out)
    deadline = time.monotonic() + timeout
    while any(lock.exists() for lock in locks) and time.monotonic() < deadline:
        time.sleep(0.5)


def git_failed(error: Exception) -> bool:
    """Whether a Git command Copier ran failed (a plumbum ProcessExecutionError)."""
    argv = getattr(error, "argv", None)
    return bool(argv) and PureWindowsPath(str(argv[0])).stem.lower() == "git"  # Splits on / and \ on any OS.


@contextmanager
def own_ignore_rules() -> Iterator[None]:
    """Run Copier's Git commands without the user's ignore rules.

    For a template with uncommitted changes, Copier builds a commit with `git add`, which would leave out every
    template file that matches them. They come from core.excludesFile, and from info/exclude in init.templateDir.
    """
    count = int(local.env.get("GIT_CONFIG_COUNT") or 0)
    with tempfile.TemporaryDirectory(prefix="newproj-git-", ignore_cleanup_errors=True) as empty:
        with local.env(**{"GIT_TEMPLATE_DIR": empty, "GIT_CONFIG_COUNT": str(count + 1),
                          f"GIT_CONFIG_KEY_{count}": "core.excludesFile",
                          f"GIT_CONFIG_VALUE_{count}": (Path(empty) / "none").as_posix()}):
            yield


def copy(src: Path, target: Path, ref: str, options: dict) -> None:
    """`copier copy` from a local repository, retried once if a Git command fails (#35).

    Copier removes a destination it created when rendering fails, and its Git commands
    run before it writes any file, so the retry starts from the same state.
    """
    for attempt in (1, 2):
        wait_for_maintenance(src)
        try:
            with own_ignore_rules():
                copier.run_copy(str(src), target, vcs_ref=ref, **options)
            return
        except Exception as error:
            if attempt == 2 or not git_failed(error):
                raise
            print(f"Cloning the template failed, possibly during Git maintenance; retrying once: {error}",
                  file=sys.stderr)


def render(answers: dict[str, object], target: Path, template_path: Path | None, quiet: bool = False) -> None:
    """Run `copier copy` at the CLI's tag, or from `template_path`. Runs no Copier tasks (spec 19.3).

    `answers` are the template's answers. Copier never asks: a question without an answer gets the
    template's default. `quiet` hides Copier's list of the files it writes.
    """
    options = dict(data=answers, defaults=True, skip_tasks=True, quiet=quiet)
    if template_path is not None:
        # HEAD renders the working tree, uncommitted changes included, even when the
        # directory is a Git repository with release tags (E-002).
        copy(template_path.resolve(), target, "HEAD", options)
        return
    name_tag = tag()
    clone = template_clone(name_tag)
    copy(clone, target, name_tag, options)
    # Record the repository URL, not this machine's cache path, so the answers file
    # works on every machine and leaks no local path.
    recorded = target / ANSWERS
    lines = recorded.read_bytes().decode("utf-8").splitlines(keepends=True)
    lines = [f"_src_path: {TEMPLATE_URL}\n" if line.startswith("_src_path:") else line for line in lines]
    recorded.write_bytes("".join(lines).encode("utf-8"))
