"""`newproj new`: create a project from the template, commit it, and optionally publish it (spec section 20.1)."""

from __future__ import annotations

import argparse
import glob
import keyword
import os
import re
import shlex
import sys
import tomllib
from fnmatch import fnmatchcase
from importlib.metadata import version
from pathlib import Path, PurePath

from newproj import facts, source
from newproj.tools import git_config, run, which

NAME = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
HOOKS_PATH = ".githooks"
SET_HEAD = ["git", "remote", "set-head", "origin", "--auto"]
LOCK = ["uv", "lock"]
# The starter's development tools and everything they depend on: a project with one of these names could not
# be locked.
STARTER_PACKAGES = {"colorama", "iniconfig", "packaging", "pluggy", "pygments", "pytest", "ruff"}
# Command names the starter's command cannot have: uv reserves Python's, pygments installs pygmentize, and the
# virtual environment has its own activate and deactivate scripts.
RESERVED_COMMAND = re.compile(r"python\d*w?|pygmentize|activate|deactivate")
# Standard library modules that only some Python versions from 3.11 on have. The project may run on another
# version than newproj, so sys.stdlib_module_names is not enough.
OTHER_STDLIB = {"aifc", "annotationlib", "asynchat", "asyncore", "audioop", "cgi", "cgitb", "chunk", "compression",
                "crypt", "distutils", "imghdr", "imp", "lib2to3", "mailcap", "msilib", "nis", "nntplib",
                "ossaudiodev", "pipes", "profiling", "smtpd", "sndhdr", "spwd", "sunau", "telnetlib", "uu", "xdrlib"}
# Import names that something else already uses: pytest ships py.py, the starter has tests/test_main.py, and
# ruff skips directories with the last four names.
TAKEN_MODULES = {"py", "test_main", "tests", "build", "dist", "node_modules", "venv"}


def add_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("name", help="project name and directory (lowercase letters, digits, and hyphens)")
    parser.add_argument("--public", action="store_true", help="create the GitHub repository as public (default: private)")
    parser.add_argument("--no-remote", action="store_true", help="skip GitHub repository creation")
    parser.add_argument("--owner", help="GitHub user or organization (default: the authenticated gh user)")
    facts.add_arguments(parser)
    # Development and tests only (ERRATA E-002): render a local directory instead of the tagged template.
    parser.add_argument("--template-path", type=Path, help=argparse.SUPPRESS)


def quoted(text: str) -> str:
    """The text as one argument of a command to paste into a POSIX shell, or PowerShell on Windows."""
    windows = os.name == "nt"
    if re.fullmatch(r"[\w@+=:./\\~-]+" if windows else r"[\w@%+=:,./~-]+", text):
        return text
    if windows and re.search(r"[$`]", text):
        return "'" + text.replace("'", "''") + "'"
    if not windows and re.search(r'["$`\\!]', text):
        return shlex.quote(text)
    return f'"{text}"'


def shown(path: Path) -> str:
    return quoted(str(path))


def change_directory(path: Path) -> str:
    # PowerShell's cd reads square brackets, even quoted, as a pattern.
    command = "Set-Location -LiteralPath" if os.name == "nt" and re.search(r"[\[\]]", str(path)) else "cd"
    return f"{command} {shown(path)}"


def command_line(args: list[str]) -> str:
    return " ".join(quoted(arg) for arg in args)


def preflight(args: argparse.Namespace, target: Path) -> tuple[list[str], str]:
    """Problems that stop `new` before anything is written, and the GitHub owner."""
    problems = []
    if not NAME.fullmatch(args.name):
        problems.append(f"invalid project name {args.name!r}: use lowercase letters, digits, and single hyphens only")
    if target.exists() and not (target.is_dir() and not any(target.iterdir())):
        problems.append(f"{shown(target)} already exists and is not an empty directory")
    if args.template_path is not None and not (args.template_path / "copier.yml").is_file():
        problems.append(f"--template-path {shown(args.template_path)} has no copier.yml")
    if which("git") is None:
        problems.append("git is not installed or not on PATH (spec section 21)")
    else:
        for key in ("user.name", "user.email"):
            if not git_config(key):
                problems.append(f'Git {key} is not set: git config --global {key} "<{key.split(".")[1]}>"')
    owner = args.owner or ""
    if not args.no_remote:
        if which("gh") is None:
            problems.append("gh is not installed or not on PATH; install it (spec section 21) or pass --no-remote")
        elif not run("gh", "auth", "status").ok:
            problems.append("gh is not authenticated: run gh auth login, or pass --no-remote")
        elif not owner:
            result = run("gh", "api", "user", "--jq", ".login")
            owner = result.out if result.ok else ""
            if not owner:
                problems.append(f"could not read the GitHub user from gh api user ({result.err or 'empty reply'}); "
                                "pass --owner")
    return problems, owner


def package_name(name: str) -> str:
    """The import name of the starter's package: the project name, changed where Python could not import it."""
    package = name.replace("-", "_")
    if package[0].isdigit():
        return f"app_{package}"
    if keyword.iskeyword(package) or package in sys.stdlib_module_names | OTHER_STDLIB | TAKEN_MODULES:
        return f"{package}_app"
    return package


def glob_matches(parts: tuple[str, ...], pattern: tuple[str, ...]) -> bool:
    """Whether the whole path matches, with `**` for any number of directories, but at the end for at least one."""
    if not pattern:
        return not parts
    if pattern == ("**",):
        return bool(parts)
    if pattern[0] == "**":
        return any(glob_matches(parts[start:], pattern[1:]) for start in range(len(parts) + 1))
    return bool(parts) and fnmatchcase(parts[0], pattern[0]) and glob_matches(parts[1:], pattern[1:])


def uv_workspace(target: Path) -> Path | None:
    """The directory of the uv workspace that the project would be a member of. There `uv lock` changes the
    workspace's uv.lock and creates none for the project. Like uv, only the nearest pyproject.toml counts. When it
    is not valid, this finds no workspace, and `uv lock` reports the error."""
    for parent in target.parents:
        file = parent / "pyproject.toml"
        if not file.is_file():
            continue
        root = glob.escape(str(parent))
        try:
            workspace = tomllib.loads(file.read_text(encoding="utf-8"))["tool"]["uv"]["workspace"]
            members, exclude = ([PurePath(root, os.path.normpath(pattern))
                                 for pattern in workspace.get(key, [])] for key in ("members", "exclude"))
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            return None
        member = any(glob_matches(target.parts, pattern.parts) for pattern in members)
        # In `exclude`, unlike in `members`, uv lets `*` match across directories.
        excluded = any(glob_matches(target.parts, pattern.parts) or fnmatchcase(target.as_posix(), pattern.as_posix())
                       for pattern in exclude)
        return parent if member and not excluded else None
    return None


def starter_problems(target: Path, languages: list[str]) -> list[str]:
    """Problems that stop the Python starter (ERRATA E-028) before anything is written."""
    if facts.STARTER_LANGUAGE not in languages:
        return []
    name = target.name
    problems = []
    if which("uv") is None:
        problems.append("uv is not installed or not on PATH; the Python starter needs it (spec section 21)")
    if name in STARTER_PACKAGES:
        problems.append(f"the Python starter uses a package named {name}; choose another project name")
    if RESERVED_COMMAND.fullmatch(name):
        problems.append(f"the Python starter cannot add a command named {name}; choose another project name")
    workspace = uv_workspace(target)
    if workspace is not None:
        problems.append(f"{shown(target)} would be a member of the uv workspace in {shown(workspace)} and could not have "
                        f"its own uv.lock; use another directory, or add {target.relative_to(workspace).as_posix()} to "
                        "exclude under [tool.uv.workspace] there")
    return problems


def generated_files(target: Path) -> list[str]:
    """Every file Copier wrote; the target was absent or empty before rendering."""
    return sorted(p.relative_to(target).as_posix() for p in target.rglob("*") if p.is_file())


def git_or_fail(target: Path, *args: str, capture: bool = True) -> None:
    result = run("git", *args, cwd=target, capture=capture)
    if not result.ok:
        raise RuntimeError(f"git {' '.join(args)} failed: {result.err or f'exit code {result.code}'}")


def lock(target: Path) -> bool:
    """Create uv.lock, showing uv's own output."""
    print("Creating uv.lock...", flush=True)
    try:
        ok = run(*LOCK, cwd=target, capture=False, timeout=None).ok
    except KeyboardInterrupt:
        return False
    return ok and (target / "uv.lock").is_file()


def commit_message() -> str:
    return f"Initialize from project-template v{version('newproj')}"


def create_repository(args: argparse.Namespace, owner: str) -> list[str]:
    return ["gh", "repo", "create", f"{owner}/{args.name}", "--public" if args.public else "--private",
            "--source", ".", "--remote", "origin", "--push"]


def print_unlocked(args: argparse.Namespace, owner: str, target: Path) -> None:
    """How to finish by hand when uv.lock could not be created."""
    # The user's global ignore rules must not leave any file out; the project's own rules still apply.
    steps = [LOCK, ["git", "init", "-b", "main"], ["git", "config", "core.hooksPath", HOOKS_PATH],
             ["git", "-c", "core.excludesFile=", "add", "-A"], ["git", "commit", "-m", commit_message()]]
    if not args.no_remote:
        steps += [create_repository(args, owner), SET_HEAD]
    print(f"newproj new: uv lock did not create uv.lock, so nothing was committed. "
          f"The project files are in {shown(target)}.", file=sys.stderr)
    print("Once the cause is fixed, finish with:", file=sys.stderr)
    print(f"  {change_directory(target)}", file=sys.stderr)
    for step in steps:
        print(f"  {command_line(step)}", file=sys.stderr)


def commit(target: Path, files: list[str]) -> str:
    message = commit_message()
    git_or_fail(target, "init", "--quiet", "-b", "main")
    git_or_fail(target, "config", "core.hooksPath", HOOKS_PATH)
    for start in range(0, len(files), 100):
        # These are exactly the files newproj created; the user's global ignore rules must not leave any out.
        git_or_fail(target, "add", "--force", "--", *files[start:start + 100])
    git_or_fail(target, "commit", "--quiet", "-m", message, capture=False)
    return message


def publish(args: argparse.Namespace, owner: str, target: Path) -> int:
    """Create the GitHub repository, push, and set origin/HEAD. Prints recovery commands on failure."""
    repo = f"{owner}/{args.name}"
    create = create_repository(args, owner)
    print(f"Creating the GitHub repository {repo}...")
    result = run(*create, cwd=target, capture=False, timeout=None)
    if result.ok:
        result = run(*SET_HEAD, cwd=target)
        if result.ok:
            print(f"Pushed to {repo}; origin/HEAD is set.")
            return 0
    if result.err:
        print(result.err, file=sys.stderr)
    has_origin = bool(git_config("remote.origin.url", cwd=target))
    pushed = run("git", "rev-parse", "--verify", "--quiet", "refs/remotes/origin/main", cwd=target).ok
    if not has_origin:
        steps = [create, SET_HEAD]
    elif not pushed:
        steps = [["git", "push", "-u", "origin", "main"], SET_HEAD]
    else:
        steps = [SET_HEAD]
    print(f"\nThe remote setup failed. The local project at {shown(target)} is complete and committed.",
          file=sys.stderr)
    print("To finish the remote setup, run:", file=sys.stderr)
    print(f"  {change_directory(target)}", file=sys.stderr)
    for step in steps:
        print(f"  {command_line(step)}", file=sys.stderr)
    if not has_origin:
        print(f"If {repo} was created on GitHub before the failure, replace the gh command with:\n"
              f"  git remote add origin https://github.com/{repo}.git\n"
              "  git push -u origin main", file=sys.stderr)
    return 1


def fail(problems: list[str]) -> int:
    print("newproj new: preflight failed; nothing was written:", file=sys.stderr)
    for problem in problems:
        print(f"  - {problem}", file=sys.stderr)
    return 1


def unanswered(args: argparse.Namespace) -> list[str]:
    """The problem that questions without an option cannot be asked, if there are any."""
    missing = facts.missing_options(args)
    if not missing:
        return []
    return ["stdin is not a terminal or has ended, so these options are required (text options also take skip or todo):"
            + "".join(f"\n      {option}" for option in missing)]


def main(args: argparse.Namespace) -> int:
    target = Path.cwd() / args.name
    problems, owner = preflight(args, target)
    answers, invalid = facts.from_options(args)
    problems += invalid + facts.conflicts(args, answers)
    if "languages" in answers:
        problems += starter_problems(target, answers["languages"])
    if not facts.interactive():
        problems += unanswered(args)
    if problems:
        return fail(problems)
    try:
        if "languages" not in answers:
            answers["languages"] = facts.ask_languages()
            problems = starter_problems(target, answers["languages"])
            if problems:
                return fail(problems)
        facts.ask(answers, [facts.LICENSE])
        problems = facts.conflicts(args, answers)  # options that the languages or the license rule out
        if problems:
            return fail(problems)
        starter = facts.STARTER_LANGUAGE in answers["languages"]
        facts.ask(answers, facts.asked(answers["languages"]))
    except EOFError:  # Windows reports the empty device NUL as a terminal.
        print()
        return fail(unanswered(args))
    except KeyboardInterrupt:
        print("\nnewproj new: cancelled; nothing was written", file=sys.stderr)
        return 130
    data = {"project_name": args.name, "starter": starter, **answers}
    if starter:
        data["package"] = package_name(args.name)
    try:
        source.render(data, target, args.template_path)
    except source.SourceError as error:
        print(f"newproj new: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("newproj new: cancelled", file=sys.stderr)
        return 130
    except Exception as error:  # Copier removes a destination it created when rendering fails.
        print(f"newproj new: copier copy failed: {error}", file=sys.stderr)
        return 1
    return finish(args, owner, target, starter, facts.open_items(answers))


def finish(args: argparse.Namespace, owner: str, target: Path, starter: bool, open_items: str) -> int:
    """Lock, commit, and publish the rendered project, then print the open items."""
    if starter and not lock(target):
        print_unlocked(args, owner, target)
        if open_items:
            print(f"\n{open_items}")
        return 1
    files = generated_files(target)
    try:
        message = commit(target, files)
    except RuntimeError as error:
        print(f"newproj new: {error}", file=sys.stderr)
        print(f"The rendered files are in {shown(target)}.", file=sys.stderr)
        if open_items:
            print(f"\n{open_items}")
        return 1
    print(f"Created {shown(target)} and committed {len(files)} files: {message}", flush=True)
    code = 0 if args.no_remote else publish(args, owner, target)
    print(f"\n{open_items or 'Nothing is left to fill in.'}", flush=True)
    return code
