"""`newproj new` (spec section 20.1), with a fake gh and local bare repositories as remotes."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tomllib
from collections.abc import Iterator
from importlib.metadata import version
from pathlib import Path

import pytest

from conftest import Env, git, newproj, options, python_options, write_gitconfig
from newproj import facts, new, source

TAG = f"v{version('newproj')}"
MESSAGE = f"Initialize from project-template {TAG}"


def new_local(env: Env, *args: str) -> int:
    return newproj("new", "demo", *options(), "--template-path", str(env.template), *args)


def assert_committed(project: Path) -> None:
    assert git(project, "log", "--format=%s") == MESSAGE
    assert git(project, "status", "--porcelain", "--untracked-files=all") == ""
    assert git(project, "branch", "--show-current") == "main"
    assert git(project, "config", "core.hooksPath") == ".githooks"


# AC-1: local repository


def test_new_no_remote(env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    assert new_local(env, "--no-remote") == 0
    project = env.work / "demo"
    assert_committed(project)
    tracked = set(git(project, "ls-files").splitlines())
    on_disk = {p.relative_to(project).as_posix() for p in project.rglob("*")
               if p.is_file() and ".git" not in p.relative_to(project).parts[:1]}
    assert tracked == on_disk
    assert ".githooks/commit-msg" in tracked
    assert env.gh_calls() == []
    assert MESSAGE in capfd.readouterr().out


def test_new_runs_no_copier_tasks(env: Env, monkeypatch: pytest.MonkeyPatch) -> None:
    calls = []
    original = source.copier.run_copy

    def spy(*args: object, **kwargs: object) -> object:
        calls.append(kwargs)
        return original(*args, **kwargs)

    monkeypatch.setattr(source.copier, "run_copy", spy)
    assert new_local(env, "--no-remote") == 0
    assert len(calls) == 1 and calls[0]["skip_tasks"] is True
    assert calls[0]["defaults"] is True  # Copier itself never asks


def test_new_into_empty_directory(env: Env) -> None:
    (env.work / "demo").mkdir()
    assert new_local(env, "--no-remote") == 0
    assert_committed(env.work / "demo")


# AC-1: remote


def test_new_with_remote(env: Env) -> None:
    assert new_local(env) == 0
    project = env.work / "demo"
    assert_committed(project)
    remote = env.remotes / "fake-user" / "demo.git"
    assert git(project, "remote", "get-url", "origin") == str(remote)
    assert git(remote, "rev-parse", "main") == git(project, "rev-parse", "HEAD")
    assert git(project, "symbolic-ref", "refs/remotes/origin/HEAD") == "refs/remotes/origin/main"
    calls = env.gh_calls()
    assert "api user --jq .login" in calls
    assert "repo create fake-user/demo --private --source . --remote origin --push" in calls


def test_new_public_with_owner(env: Env) -> None:
    assert new_local(env, "--public", "--owner", "some-org") == 0
    calls = env.gh_calls()
    assert not any(call.startswith("api user") for call in calls)
    assert "repo create some-org/demo --public --source . --remote origin --push" in calls
    assert (env.remotes / "some-org" / "demo.git").is_dir()


def test_new_remote_failure(env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    env.gh_mode("fail-create")
    assert new_local(env) == 1
    project = env.work / "demo"
    assert_committed(project)
    err = capfd.readouterr().err
    assert "is complete and committed" in err
    assert f"cd {new.shown(project)}" in err
    assert "gh repo create fake-user/demo --private --source . --remote origin --push" in err
    assert "git remote set-head origin --auto" in err
    # The project is usable: doctor finds nothing wrong with it.
    assert newproj("doctor", str(project)) == 0
    assert "0 FAIL" in capfd.readouterr().out


def test_new_remote_failure_after_create(env: Env, monkeypatch: pytest.MonkeyPatch,
                                         capfd: pytest.CaptureFixture[str]) -> None:
    # origin exists and is pushed, but setting origin/HEAD fails: only that step remains.
    original = new.run

    def failing_set_head(*args: str, **kwargs: object) -> object:
        if list(args) == new.SET_HEAD:
            return original("git", "remote", "set-head", "origin", "no-such-branch", cwd=kwargs.get("cwd"))
        return original(*args, **kwargs)

    monkeypatch.setattr(new, "run", failing_set_head)
    assert new_local(env) == 1
    err = capfd.readouterr().err
    assert "gh repo create" not in err.split("To finish the remote setup, run:")[1]
    assert "  git remote set-head origin --auto" in err


# AC-1: preflight


def assert_preflight_fails(capfd: pytest.CaptureFixture[str], code: int, *expected: str) -> None:
    assert code == 1
    err = capfd.readouterr().err
    assert "preflight failed" in err
    for text in expected:
        assert text in err


def test_preflight_invalid_name(env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    code = newproj("new", "Bad_Name", *options(), "--no-remote", "--template-path", str(env.template))
    assert_preflight_fails(capfd, code, "invalid project name")
    assert not (env.work / "Bad_Name").exists()


def test_preflight_target_not_empty(env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    (env.work / "demo").mkdir()
    (env.work / "demo" / "file.txt").write_text("x", encoding="utf-8")
    assert_preflight_fails(capfd, new_local(env, "--no-remote"), "not an empty directory")
    assert [p.name for p in (env.work / "demo").iterdir()] == ["file.txt"]


def test_preflight_target_is_file(env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    (env.work / "demo").write_text("x", encoding="utf-8")
    assert_preflight_fails(capfd, new_local(env, "--no-remote"), "not an empty directory")


def test_preflight_git_missing(env: Env, monkeypatch: pytest.MonkeyPatch,
                               capfd: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setenv("PATH", str(env.bin))
    assert_preflight_fails(capfd, new_local(env, "--no-remote"), "git is not installed")
    assert not (env.work / "demo").exists()


@pytest.mark.parametrize("key", ["user.name", "user.email"])
def test_preflight_identity_missing(key: str, env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    write_gitconfig(env.gitconfig, identity=False)
    other = "user.email" if key == "user.name" else "user.name"
    git(env.work, "config", "--global", other, "x@example.com" if other == "user.email" else "X")
    assert_preflight_fails(capfd, new_local(env, "--no-remote"), f"Git {key} is not set")
    assert not (env.work / "demo").exists()


def test_preflight_gh_missing(env: Env, monkeypatch: pytest.MonkeyPatch,
                              capfd: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr(new, "which", lambda tool: None if tool == "gh" else shutil.which(tool))
    assert_preflight_fails(capfd, new_local(env), "gh is not installed")
    assert not (env.work / "demo").exists()


def test_preflight_gh_unauthenticated(env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    env.gh_mode("unauthenticated")
    assert_preflight_fails(capfd, new_local(env), "gh is not authenticated")
    assert not (env.work / "demo").exists()


def test_preflight_owner_unknown(env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    env.gh_mode("no-user")
    assert_preflight_fails(capfd, new_local(env), "could not read the GitHub user", "pass --owner")
    assert not (env.work / "demo").exists()


def test_preflight_owner_flag_skips_gh_api(env: Env) -> None:
    env.gh_mode("no-user")
    assert new_local(env, "--owner", "some-org") == 0


def test_preflight_template_path_without_copier_yml(env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    code = newproj("new", "demo", *options(), "--no-remote", "--template-path", str(env.tmp))
    assert_preflight_fails(capfd, code, "has no copier.yml")


def test_preflight_reports_every_problem(env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    write_gitconfig(env.gitconfig, identity=False)
    env.gh_mode("unauthenticated")
    code = newproj("new", "Bad", *options(), "--template-path", str(env.template))
    assert_preflight_fails(capfd, code, "invalid project name", "user.name", "user.email", "not authenticated")


# AC-1: template source


def test_template_path_renders_working_tree_of_tagged_repository(env: Env, upstream: Path) -> None:
    git(upstream, "tag", "v0.0.1")
    (upstream / "template" / "development-change.txt").write_text("committed\n", encoding="utf-8")
    git(upstream, "add", "-A")
    git(upstream, "commit", "--quiet", "-m", "Change after the tag")
    (upstream / "template" / "dirty-change.txt").write_text("uncommitted\n", encoding="utf-8")
    assert new_local(env, "--no-remote") == 0
    project = env.work / "demo"
    assert_committed(project)
    assert (project / "development-change.txt").is_file()
    assert (project / "dirty-change.txt").is_file()
    assert "_commit: v0.0.1\n" not in (project / ".copier-answers.yml").read_text(encoding="utf-8")


def test_template_from_cached_clone(env: Env, upstream: Path) -> None:
    git(upstream, "tag", TAG)
    assert newproj("new", "demo", *options(), "--no-remote") == 0
    project = env.work / "demo"
    assert_committed(project)
    answers = (project / ".copier-answers.yml").read_text(encoding="utf-8")
    assert f"_commit: {TAG}\n" in answers
    assert f"_src_path: {source.TEMPLATE_URL}\n" in answers
    assert str(env.tmp / "cache") not in answers
    assert (env.tmp / "cache" / "template.git" / "HEAD").is_file()


def test_template_offline_with_cached_tag(env: Env, upstream: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    git(upstream, "tag", TAG)
    assert newproj("new", "first", *options(), "--no-remote") == 0
    monkeypatch.setattr(source, "TEMPLATE_URL", str(env.tmp / "unreachable"))
    assert newproj("new", "second", *options(), "--no-remote") == 0
    assert_committed(env.work / "second")


def test_template_fetches_missing_tag(env: Env, upstream: Path) -> None:
    git(upstream, "tag", "v0.0.1")
    source.template_clone("v0.0.1")
    assert not source.has_tag(env.tmp / "cache" / "template.git", TAG)
    git(upstream, "tag", TAG)
    assert newproj("new", "demo", *options(), "--no-remote") == 0
    assert source.has_tag(env.tmp / "cache" / "template.git", TAG)


def test_template_tag_not_found(env: Env, upstream: Path, capfd: pytest.CaptureFixture[str]) -> None:
    assert newproj("new", "demo", *options(), "--no-remote") == 1
    err = capfd.readouterr().err
    assert f"the template tag {TAG} is not in the cached clone" in err
    assert "has no such tag" in err
    assert not (env.work / "demo").exists()


def test_template_unreachable(env: Env, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr(source, "TEMPLATE_URL", str(env.tmp / "unreachable"))
    monkeypatch.setattr(source, "cache_dir", lambda: env.tmp / "cache")
    assert newproj("new", "demo", *options(), "--no-remote") == 1
    assert "could not clone the template repository" in capfd.readouterr().err
    assert not (env.work / "demo").exists()


@pytest.mark.parametrize("platform, expected", [
    ("darwin", ("Library", "Caches", "newproj")),
    ("linux", (".cache", "newproj")),
    ("win32", ("AppData", "Local", "newproj", "Cache")),
])
def test_cache_dir(platform: str, expected: tuple[str, ...], env: Env, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(source.sys, "platform", platform)
    assert source.cache_dir().parts[-len(expected):] == expected
    assert str(source.cache_dir()).startswith(os.environ["HOME"])


# E-028: questions in a terminal


def in_terminal(monkeypatch: pytest.MonkeyPatch, *answers: str) -> Iterator[str]:
    """Make `newproj` believe it runs in a terminal, where the user types `answers`."""
    remaining = iter(answers)
    monkeypatch.setattr(facts, "interactive", lambda: True)

    def typed(prompt: str) -> str:
        try:
            return next(remaining)
        except StopIteration:
            raise EOFError from None

    monkeypatch.setattr("builtins.input", typed)
    return remaining


def read(path: Path) -> str:
    return path.read_bytes().decode("utf-8")


def new_bare(env: Env, *args: str) -> int:
    return newproj("new", "demo", "--no-remote", "--template-path", str(env.template), *args)


def test_terminal_asks_for_every_fact(env: Env, monkeypatch: pytest.MonkeyPatch,
                                      capfd: pytest.CaptureFixture[str]) -> None:
    left = in_terminal(monkeypatch, "", "cobol", "Rust, go", "", "mit", "", "Ann", "  ", "A demo.", "", "none",
                       "cargo test", "SKIP", "Todo", "", "agent", "payments")
    assert new_bare(env) == 0
    assert list(left) == []
    out = capfd.readouterr().out
    questions = [line for line in out.splitlines() if "?" in line and line.endswith(")")]
    assert len(questions) == 10
    for question in questions:
        if "languages" not in question and "License?" not in question:
            assert "skip leaves it out" in question and "todo keeps it as a TODO" in question, question
    assert "'cobol' is not one of" in out
    agents = read(env.work / "demo" / "AGENTS.md")
    assert "\nA demo.\n" in agents
    assert ("## Commands\n\n- Build: none\n- Test: `cargo test`\n- Lint and format: TODO: add the command, or none.\n"
            "\n## Environment") in agents
    assert "- Commits: the agent commits its own work" in agents
    assert "- Always formal tier: payments\n" in agents
    assert "Copyright (c) Ann\n" in read(env.work / "demo" / "LICENSE")
    gitignore = read(env.work / "demo" / ".gitignore")
    assert "# Rust\n" in gitignore and "# Go\n" in gitignore


def test_terminal_does_not_ask_for_commands_with_python(env: Env, monkeypatch: pytest.MonkeyPatch,
                                                        capfd: pytest.CaptureFixture[str]) -> None:
    left = in_terminal(monkeypatch, "python, go", "none", "A demo.", "user", "none")
    assert new_bare(env) == 0
    assert list(left) == []
    assert "command?" not in capfd.readouterr().out
    assert (env.work / "demo" / "pyproject.toml").is_file()


def test_terminal_asks_only_what_options_leave_open(env: Env, monkeypatch: pytest.MonkeyPatch) -> None:
    left = in_terminal(monkeypatch, "Ann", "none")
    assert new_bare(env, *options(license="MIT", formal_areas=None)) == 0
    assert list(left) == []


@pytest.mark.parametrize("typed", [[], ["go", "none", "A demo."]])
def test_terminal_closed_input_writes_nothing(typed: list[str], env: Env, monkeypatch: pytest.MonkeyPatch,
                                              capfd: pytest.CaptureFixture[str]) -> None:
    in_terminal(monkeypatch, *typed)
    assert new_bare(env) != 0
    assert "nothing was written" in capfd.readouterr().err
    assert not (env.work / "demo").exists()


@pytest.mark.parametrize("args, typed, message", [
    (options(language=None, build="todo", test="skip", run=None, lint=None), ["python"], "--build does not apply"),
    (options(license=None, copyright_holder="todo"), ["none"], "--copyright-holder applies only"),
])
def test_terminal_answer_that_rules_out_an_option(args: list[str], typed: list[str], message: str, env: Env,
                                                  monkeypatch: pytest.MonkeyPatch,
                                                  capfd: pytest.CaptureFixture[str]) -> None:
    in_terminal(monkeypatch, *typed)
    assert new_bare(env, *args) == 1
    assert message in capfd.readouterr().err
    assert not (env.work / "demo").exists()


# E-028: options without a terminal


def test_missing_options_are_all_listed(env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    assert new_bare(env, "--description", "skip") == 1
    err = capfd.readouterr().err
    listed = [line.strip() for line in err.splitlines() if line.startswith("      ")]
    commands = [f"{name} (unless --language includes python)" for name in ["--build", "--test", "--run", "--lint"]]
    assert listed == ["--language", "--license", "--copyright-holder (with --license MIT)", *commands, "--commits",
                      "--formal-areas"]
    assert not (env.work / "demo").exists()


def test_missing_options_follow_the_choices(env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    assert new_bare(env, "--language", "python", "--license", "MIT") == 1
    err = capfd.readouterr().err
    listed = [line.strip() for line in err.splitlines() if line.startswith("      ")]
    assert listed == ["--description", "--copyright-holder", "--commits", "--formal-areas"]


@pytest.mark.parametrize("args, message", [
    (options(description=""), "--description: an answer is required"),
    (options(description="two\nlines"), "--description: use a single line"),
    (options(description="TODO: later"), "--description: this reads as a TODO placeholder"),
    (options(language="cobol"), "--language: 'cobol' is not one of"),
    (options(language=""), "--language: choose at least one"),
    (options(license="todo"), "--license: 'todo' is not one of"),
    (options(language="python"), "--test does not apply with --language python"),
    (options(copyright_holder="Ann"), "--copyright-holder applies only with --license MIT"),
])
def test_invalid_options(args: list[str], message: str, env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    assert new_bare(env, *args) == 1
    assert message in capfd.readouterr().err
    assert not (env.work / "demo").exists()


def last_block(out: str) -> list[str]:
    return out.rstrip("\n").split("\n\n")[-1].splitlines()


def test_summary_lists_todo_and_skipped_items(env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    args = options(description="todo", license="MIT", copyright_holder="todo", build="skip", test="todo",
                   commits="skip", formal_areas="skip")
    assert newproj("new", "demo", *args, "--template-path", str(env.template)) == 0  # with a remote
    assert last_block(capfd.readouterr().out) == [
        "Marked TODO, to fill in:", "  description (AGENTS.md, README.md)", "  copyright holder (LICENSE)",
        "  test command (AGENTS.md)", "Skipped, left out:", "  build command (AGENTS.md)",
        "  who makes commits (AGENTS.md)", "  areas that always need extra care (AGENTS.md)"]


def test_summary_when_nothing_is_left(env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    assert new_local(env, "--no-remote") == 0
    assert last_block(capfd.readouterr().out) == ["Nothing is left to fill in."]


# E-028: the Python starter


def test_starter_is_committed_with_its_lockfile(env: Env) -> None:
    assert new_bare(env, *python_options()) == 0
    project = env.work / "demo"
    assert_committed(project)
    tracked = git(project, "ls-files").splitlines()
    for name in ["pyproject.toml", "uv.lock", "src/demo/__init__.py", "tests/test_main.py"]:
        assert name in tracked


def test_no_starter_without_python(env: Env) -> None:
    assert new_local(env, "--no-remote") == 0
    for name in ["pyproject.toml", "uv.lock", "src", "tests"]:
        assert not (env.work / "demo" / name).exists()


@pytest.mark.parametrize("terminal", [False, True])
def test_starter_without_uv_writes_nothing(terminal: bool, env: Env, monkeypatch: pytest.MonkeyPatch,
                                           capfd: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr(new, "which", lambda tool: None if tool == "uv" else shutil.which(tool))
    if terminal:
        in_terminal(monkeypatch, "python")
        assert new_bare(env) == 1
    else:
        assert new_bare(env, *python_options()) == 1
    assert "uv is not installed" in capfd.readouterr().err
    assert not (env.work / "demo").exists()


@pytest.mark.parametrize("members, exclude, member", [
    (["*"], [], True), (["./demo/"], [], True), (["**"], [], True), (["d[a-f]mo"], [], True),
    (["demo/../demo"], [], True), (["demo/**"], [], False), (["*"], ["demo/**"], True),
    (["*"], ["demo"], False), (["packages/*"], [], False), (["*/*"], [], False),
])
def test_starter_inside_a_uv_workspace(members: list[str], exclude: list[str], member: bool, env: Env,
                                       capfd: pytest.CaptureFixture[str]) -> None:
    workspace = f"[tool.uv.workspace]\nmembers = {members}\nexclude = {exclude}\n"
    (env.work / "pyproject.toml").write_text(workspace, encoding="utf-8")
    assert new_bare(env, *python_options()) == (1 if member else 0)
    assert ("would be a member of the uv workspace" in capfd.readouterr().err) == member
    assert (env.work / "demo").exists() != member


@pytest.mark.parametrize("text", ["tool = 1", "[tool.uv]\nworkspace = false", "[tool.uv.workspace]\nmembers = 1",
                                  "[tool.uv.workspace]\nmembers = [1]", "not TOML"])
def test_invalid_parent_pyproject_is_left_to_uv(text: str, tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text(text, encoding="utf-8")
    assert new.uv_workspace(tmp_path / "demo") is None


@pytest.mark.parametrize("key, member", [("members", True), ("exclude", False)])
def test_absolute_uv_workspace_patterns(key: str, member: bool, tmp_path: Path) -> None:
    root = tmp_path / "r[1]"  # characters of a pattern in the workspace's own path
    root.mkdir()
    workspace = {"members": ["*"], "exclude": []} | {key: [(tmp_path / "r[[]1]" / "demo").as_posix()]}
    text = "[tool.uv.workspace]\n" + "".join(f"{name} = {value}\n" for name, value in workspace.items())
    (root / "pyproject.toml").write_text(text, encoding="utf-8")
    assert (new.uv_workspace(root / "demo") == root) == member


def test_input_that_ends_lists_the_missing_options(env: Env, monkeypatch: pytest.MonkeyPatch,
                                                   capfd: pytest.CaptureFixture[str]) -> None:
    in_terminal(monkeypatch)  # like NUL on Windows: a terminal without any input
    assert new_bare(env, "--language", "go", "--license", "none") == 1
    err = capfd.readouterr().err
    for option in ["--description", "--build", "--test", "--run", "--lint", "--commits", "--formal-areas"]:
        assert f"\n      {option}\n" in err + "\n"
    assert not (env.work / "demo").exists()


@pytest.mark.parametrize("answer", ["---", "***", "= =", "```", "~~~ sh", "# Title", "##", "<!-- none -->", "<div>"])
def test_description_without_visible_text_is_refused(answer: str, env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    assert new_bare(env, *python_options(description="x"), f"--description={answer}") == 1
    assert "--description: " in capfd.readouterr().err
    assert not (env.work / "demo").exists()


@pytest.mark.parametrize("option", ["--commits", "--formal-areas"])
@pytest.mark.parametrize("answer", ["<!-- decide later -->", "---"])
def test_rule_without_visible_text_is_refused(option: str, answer: str, env: Env,
                                              capfd: pytest.CaptureFixture[str]) -> None:
    assert new_bare(env, *python_options(description="x"), f"{option}={answer}") == 1
    assert f"{option}: this has no visible text" in capfd.readouterr().err
    assert not (env.work / "demo").exists()


@pytest.mark.parametrize("key, answer, accepted", [
    ("build_command", "TODO: later", False), ("build_command", "`TODO: later`", False), ("commits", "TODO: later", False),
    ("description", "TODO: later", False), ("description", "- TODO: later", False), ("description", "Searches for TODO: comments.", True),
    ("lint_command", "grep -R 'TODO:' src", True),
])
def test_only_answers_that_are_placeholders_are_refused(key: str, answer: str, accepted: bool) -> None:
    fact = next(fact for fact in facts.FACTS if fact.key == key)
    if accepted:
        assert facts.parse_text(fact, answer) == answer
    else:
        with pytest.raises(ValueError, match="answer todo to get one"):
            facts.parse_text(fact, answer)


@pytest.mark.parametrize("fact, answer", [
    (facts.DESCRIPTION, "- Run: make run"), (facts.DESCRIPTION, "Name: `Acme Sync`"), (facts.COPYRIGHT_HOLDER, "1984"), (facts.COPYRIGHT_HOLDER, "[fullname]"),
    (facts.COMMANDS[2], "echo hello\\ "),
    (facts.COMMANDS[2], "`make run`"), (facts.COMMANDS[2], "``make run``"), (facts.COMMANDS[2], "`printf \"echo yes\"`"),
])
def test_answers_doctor_would_misread_are_refused(fact: facts.Fact, answer: str) -> None:
    with pytest.raises(ValueError):
        facts.parse_text(fact, answer)


@pytest.mark.parametrize("fact, answer", [
    (facts.COPYRIGHT_HOLDER, "37"), (facts.COPYRIGHT_HOLDER, "1984 Inc"), (facts.COMMANDS[2], "`a` && `b`"),
    (facts.COMMANDS[2], "echo `date`"),
])
def test_unusual_answers_are_kept(fact: facts.Fact, answer: str) -> None:
    assert facts.parse_text(fact, answer) == answer


@pytest.mark.parametrize("answer", ["`demo` counts words.", "**Fast** word counts", "\U0001f680", "#1 word counter",
                                    "[Words](https://x) counter", "<5 ms word counts", "- counts words",
                                    "TODO (the task tracker) exports JSON.", "Searches for TODO: comments.",
                                    "Name: `demo` counts words."])
def test_accepted_descriptions_are_recognized(answer: str) -> None:
    assert facts.parse_text(facts.DESCRIPTION, answer) == answer
    assert not facts.DESCRIPTION.missing("README.md", f"# demo\n\n{answer}\n")
    assert not facts.DESCRIPTION.missing("AGENTS.md", f"# demo\n\n## Project\n\nName: `demo`\n\n{answer}\n")


@pytest.mark.skipif(sys.platform != "win32", reason="PowerShell")
@pytest.mark.parametrize("name", ["plain", "a b", "a&b", "a$HOME", "a'$b", "a`b", "a(b)", "a%USERNAME%"])
def test_printed_paths_survive_powershell(name: str) -> None:
    line = f"Write-Output {new.quoted(name)}"
    done = subprocess.run(["powershell", "-NoProfile", "-Command", line], capture_output=True, text=True)
    assert done.stdout.strip() == name


@pytest.mark.skipif(sys.platform != "win32", reason="PowerShell")
@pytest.mark.parametrize("name", ["a b", "client[1]", "c[1] $x"])
def test_printed_cd_works_in_powershell(name: str, tmp_path: Path) -> None:
    (tmp_path / name).mkdir()
    line = f"{new.change_directory(tmp_path / name)}; (Get-Location).Path"
    done = subprocess.run(["powershell", "-NoProfile", "-Command", line], capture_output=True, text=True)
    assert Path(done.stdout.strip()).name == name


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX shell")
@pytest.mark.parametrize("name", ["plain", "a b", "a&b", "a;b", "a$HOME", "a'b", 'a"b', "a`b", "a(b)", "a\\b", "a*b", "a!b"])
def test_printed_paths_survive_the_shell(name: str) -> None:
    line = new.command_line(["printf", "%s", f"/tmp/{name}"])
    assert subprocess.run(["sh", "-c", line], capture_output=True, text=True).stdout == f"/tmp/{name}"


def test_uv_workspace_exclude_crosses_directories(tmp_path: Path) -> None:
    text = "[tool.uv.workspace]\nmembers = ['*/demo']\nexclude = ['b*']\n"
    (tmp_path / "pyproject.toml").write_text(text, encoding="utf-8")
    assert new.uv_workspace(tmp_path / "a" / "demo") == tmp_path
    assert new.uv_workspace(tmp_path / "b" / "demo") is None


def test_nearest_pyproject_decides_the_uv_workspace(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text("[tool.uv.workspace]\nmembers = ['a/*']\n", encoding="utf-8")
    (tmp_path / "a").mkdir()
    assert new.uv_workspace(tmp_path / "a" / "demo") == tmp_path
    (tmp_path / "a" / "pyproject.toml").write_text("[project]\nname = 'a'\n", encoding="utf-8")
    assert new.uv_workspace(tmp_path / "a" / "demo") is None


def test_global_ignore_rules_leave_nothing_out(env: Env) -> None:
    ignore = env.tmp / "global-ignore"
    ignore.write_text("*.lock\ntests/\n", encoding="utf-8")
    subprocess.run(["git", "config", "--global", "core.excludesFile", str(ignore)], check=True)
    assert newproj("new", "demo", "--no-remote", *python_options(), "--template-path", str(env.template)) == 0
    files = git(env.work / "demo", "ls-files").splitlines()
    assert "uv.lock" in files and "tests/test_main.py" in files


def test_starter_lock_failure_is_not_committed(env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    ignore = env.tmp / "global-ignore"
    ignore.write_text("*.lock\ntests/\n", encoding="utf-8")
    subprocess.run(["git", "config", "--global", "core.excludesFile", str(ignore)], check=True)
    env.monkeypatch.setenv("FAKE_UV_MODE", "fail")
    args = python_options(commits="skip")
    assert newproj("new", "demo", *args, "--template-path", str(env.template)) == 1
    project = env.work / "demo"
    assert (project / "pyproject.toml").is_file()
    assert not (project / ".git").exists()
    assert env.gh_calls() and not any(call.startswith("repo create") for call in env.gh_calls())
    out, err = capfd.readouterr()
    assert last_block(out) == ["Skipped, left out:", "  who makes commits (AGENTS.md)"]
    steps = [line.strip() for line in err.split("finish with:")[1].strip().splitlines()]
    assert steps[:2] == [f"cd {new.shown(project)}", "uv lock"]
    assert steps[-2:] == ["gh repo create fake-user/demo --private --source . --remote origin --push",
                          "git remote set-head origin --auto"]
    # The printed Git steps finish the project.
    env.monkeypatch.setenv("FAKE_UV_MODE", "ok")
    subprocess.run([shutil.which("uv"), "lock"], cwd=project, check=True)
    git(project, "init", "-b", "main")
    git(project, "config", "core.hooksPath", ".githooks")
    (project / ".venv").mkdir()
    (project / ".venv" / "x").write_text("x\n", encoding="utf-8")
    git(project, "-c", "core.excludesFile=", "add", "-A")
    git(project, "commit", "-m", MESSAGE)
    assert steps[2:6] == ["git init -b main", "git config core.hooksPath .githooks", "git -c core.excludesFile= add -A",
                          f'git commit -m "{MESSAGE}"']
    assert_committed(project)
    files = git(project, "ls-files").splitlines()
    assert "uv.lock" in files and "tests/test_main.py" in files and ".venv/x" not in files


def test_starter_refuses_the_name_of_its_own_tool(env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    assert newproj("new", "ruff", "--no-remote", *python_options(), "--template-path", str(env.template)) == 1
    assert "choose another project name" in capfd.readouterr().err
    assert newproj("new", "ruff", "--no-remote", *options(), "--template-path", str(env.template)) == 0


@pytest.mark.parametrize("name", ["python", "python3", "pythonw", "pygmentize", "activate", "deactivate"])
def test_starter_refuses_a_reserved_command(name: str, env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    assert newproj("new", name, "--no-remote", *python_options(), "--template-path", str(env.template)) == 1
    assert f"cannot add a command named {name}" in capfd.readouterr().err
    assert not (env.work / name).exists()


def test_starter_package_is_never_ignored(env: Env) -> None:
    """The .gitignore rules of the languages cover directories such as lib/ and logs/."""
    for name in ["downloads", "lib", "env", "var", "target", "instance", "logs", "debug", "coverage", "bin"]:
        assert newproj("new", name, "--no-remote", *python_options(language=",".join(facts.LANGUAGES)),
                       "--template-path", str(env.template)) == 0, name
        assert_committed(env.work / name)
        assert f"src/{name}/__init__.py" in git(env.work / name, "ls-files").splitlines()


@pytest.mark.parametrize("name, package", [("my-app", "my_app"), ("3d-tool", "app_3d_tool"), ("class", "class_app"),
                                           ("json", "json_app"), ("test-main", "test_main_app"),
                                           ("compression", "compression_app"), ("imp", "imp_app"),
                                           ("build", "build_app"), ("lib", "lib")])
def test_package_name(name: str, package: str) -> None:
    assert new.package_name(name) == package


@pytest.fixture(scope="session")
def uv_cache() -> str:
    """The real uv cache, read before a test isolates the environment, so uv downloads little."""
    return subprocess.run(["uv", "cache", "dir"], capture_output=True, text=True, check=True).stdout.strip()


@pytest.mark.parametrize("name", ["demo", "json", "lib", "version", "foo-stubs"])  # renamed, ignored, used in the test, special in uv
def test_starter_commands_work(name: str, uv_cache: str, env: Env, monkeypatch: pytest.MonkeyPatch) -> None:
    """With the real uv, which needs the network when its cache is empty: every listed command exits 0."""
    for fake in env.bin.glob("uv*"):
        fake.unlink()
    monkeypatch.setenv("UV_CACHE_DIR", uv_cache)
    monkeypatch.setenv("UV_PYTHON", sys.executable)
    monkeypatch.delenv("VIRTUAL_ENV", raising=False)
    args = python_options(license="MIT", copyright_holder="Ann")
    assert newproj("new", name, "--no-remote", *args, "--template-path", str(env.template)) == 0
    project = env.work / name
    assert_committed(project)
    locked = {package["name"] for package in tomllib.loads(read(project / "uv.lock"))["package"]}
    assert locked - {name} <= new.STARTER_PACKAGES
    commands = dict(re.findall(r"^- (\w+): `(.+)`$", read(project / "AGENTS.md").split("## Environment")[0],
                               re.MULTILINE))
    assert list(commands) == ["Build", "Test", "Run", "Lint", "Format"]
    for command in commands.values():
        done = subprocess.run(command.split(), cwd=project, capture_output=True, text=True)
        assert done.returncode == 0, f"{command}: {done.stdout}{done.stderr}"
        if command == commands["Run"]:
            assert done.stdout.strip() == f"{name} 0.1.0"
    assert git(project, "status", "--porcelain") == ""
