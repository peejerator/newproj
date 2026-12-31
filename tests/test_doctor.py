"""`newproj doctor` (spec section 20.7, Phase 1 checks), on projects made by `newproj new`."""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

import pytest

from conftest import Env, git, newproj, options, write_gitconfig
from newproj import doctor, facts, state

LINE = re.compile(r"  (PASS|WARN|FAIL|INFO)  ?(.*)")


def run_doctor(path: Path, capfd: pytest.CaptureFixture[str]) -> tuple[int, str, list[tuple[str, str]]]:
    code = newproj("doctor", str(path))
    out = capfd.readouterr().out
    checks = [(m[1], m[2].strip()) for line in out.splitlines() if (m := LINE.fullmatch(line))]
    return code, out, checks


def levels(checks: list[tuple[str, str]], level: str) -> list[str]:
    return [message for found, message in checks if found == level]


def has(checks: list[tuple[str, str]], level: str, text: str) -> bool:
    return any(text in message for message in levels(checks, level))


def commit_all(project: Path, message: str = "Change", *extra: str) -> None:
    git(project, "add", "-A")
    git(project, "commit", "--quiet", "-m", message, *extra)


TASK = """# Task

Status: {status}
Tier: {tier}
Task ID: {task_id}
Base commit: {base}
Target branch: main

## Goal

Add a feature.

## Context

## Scope

## Acceptance criteria

- AC-1: It works.

## Relevant areas

## Validation

## Do not change

## Open questions
"""

HANDOFF = """# Handoff

Last updated: 2026-10-19
Branch: main
Task: Add a feature

## Status

{status}

## Completed

## Current working area

## Validation

## Review

{review}

## Exact next steps

## Blockers / open questions

## Relevant decisions
"""


def start_task(project: Path, status: str = "active", tier: str = "standard", task_id: str = "",
               base: str | None = None, handoff_status: str = "in progress", commit: bool = True) -> None:
    base = git(project, "rev-parse", "HEAD") if base is None else base
    (project / "TASK.md").write_text(TASK.format(status=status, tier=tier, task_id=task_id, base=base),
                                     encoding="utf-8", newline="\n")
    (project / "HANDOFF.md").write_text(HANDOFF.format(status=handoff_status, review="Outcome: none"),
                                        encoding="utf-8", newline="\n")
    if commit:
        commit_all(project, "Start task")


def record_review(project: Path) -> None:
    head = git(project, "rev-parse", "HEAD")
    contract = git(project, "hash-object", "TASK.md")
    review = (f"Outcome: PASS\nReviewer: tool/model, 2026-10-19\nReviewed at: {head}\nContract: {contract}\n"
              "Working tree clean at review: yes")
    (project / "HANDOFF.md").write_text(HANDOFF.format(status="complete", review=review),
                                        encoding="utf-8", newline="\n")
    commit_all(project, "Record review")


# AC-9: new, then doctor, then a lightweight change


def test_fresh_project_has_no_fail(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    code, out, checks = run_doctor(project, capfd)
    assert code == 0, out
    assert levels(checks, "FAIL") == []
    assert levels(checks, "WARN") == []
    assert has(checks, "INFO", "Template version: development render from")
    assert has(checks, "INFO", "Template update check: arrives with newproj update")
    assert has(checks, "PASS", "Default branch: main")
    assert has(checks, "INFO", "git remote set-head <remote> --auto")
    assert has(checks, "PASS", "the 6 skills, and their pointers")


def test_lightweight_change_keeps_no_fail(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    with (project / "README.md").open("a", encoding="utf-8", newline="\n") as stream:
        stream.write("\nBuild with make.\n")
    (project / "src").mkdir()
    (project / "src" / "main.py").write_text("print('hello')\n", encoding="utf-8", newline="\n")
    commit_all(project, "Add main.py")
    code, out, checks = run_doctor(project, capfd)
    assert code == 0, out
    assert levels(checks, "FAIL") == []


# AC-2: outside a managed project


def test_outside_project(env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    code, out, checks = run_doctor(env.work, capfd)
    assert code == 0, out
    for text in ["git:", "gh:", "uv:", "Copier", "Git user.name: Test User", "Git user.email: test@example.com",
                 "gh is authenticated", "Git credential helper configured"]:
        assert has(checks, "PASS", text), text
    assert has(checks, "INFO", "not inside a managed project")
    assert not any(title.startswith("Project:") for title in out.splitlines())


def test_environment_problems(env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    write_gitconfig(env.gitconfig, identity=False)
    git(env.work, "config", "--global", "--unset", "credential.helper")
    env.gh_mode("unauthenticated")
    code, out, checks = run_doctor(env.work, capfd)
    assert code == 1
    assert has(checks, "FAIL", "Git user.name is not set")
    assert has(checks, "FAIL", "Git user.email is not set")
    assert has(checks, "WARN", "gh is not authenticated")
    assert has(checks, "WARN", "No Git credential setup found")
    assert "gh auth setup-git" in out


def test_ssh_key_counts_as_credentials(env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    git(env.work, "config", "--global", "--unset", "credential.helper")
    ssh = Path.home() / ".ssh"
    ssh.mkdir()
    (ssh / "id_ed25519.pub").write_text("ssh-ed25519 AAAA test\n", encoding="utf-8")
    _, _, checks = run_doctor(env.work, capfd)
    assert has(checks, "PASS", "SSH keys found")


def test_missing_tools(env: Env, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setenv("PATH", str(env.tmp / "empty"))
    code, _, checks = run_doctor(env.work, capfd)
    assert code == 1
    assert has(checks, "FAIL", "git is not available")
    assert has(checks, "WARN", "gh is not available")
    assert has(checks, "WARN", "uv is not available")


# AC-3: template version


def test_template_version_from_url(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    answers = project / ".copier-answers.yml"
    text = re.sub(r"_src_path: .*", "_src_path: https://github.com/peejerator/newproj.git",
                  answers.read_text(encoding="utf-8"))
    answers.write_text(text.replace("_src_path:", "_commit: v0.1.0\n_src_path:"), encoding="utf-8", newline="\n")
    _, _, checks = run_doctor(project, capfd)
    assert has(checks, "INFO", "Template version: v0.1.0 (from https://github.com/peejerator/newproj.git)")


def test_subdirectory_finds_project(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    code, out, _ = run_doctor(project / "docs", capfd)
    assert code == 0
    assert f"Project: {project.resolve()}" in out


# AC-3: project-owned files


@pytest.mark.parametrize("name", doctor.REQUIRED)
def test_required_file_missing(name: str, project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    (project / name).unlink()
    code, out, checks = run_doctor(project, capfd)
    assert code == 1
    assert has(checks, "FAIL", f"Required project-owned file missing: {name}")
    assert f"git checkout HEAD -- {name}" in out


def test_required_file_deleted_in_history(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    git(project, "rm", "--quiet", "docs/DECISIONS.md")
    git(project, "commit", "--quiet", "-m", "Remove decisions")
    deleted = git(project, "rev-parse", "--short=7", "HEAD")
    _, out, _ = run_doctor(project, capfd)
    assert re.search(rf"git checkout {deleted}\w*\^ -- docs/DECISIONS\.md", out)


@pytest.mark.parametrize("name", ["CLAUDE.md", "README.md", ".env.example"])
def test_optional_file_missing(name: str, project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    (project / name).unlink()
    code, _, checks = run_doctor(project, capfd)
    assert code == 0
    assert has(checks, "WARN", f"Optional project-owned file missing: {name}")


def test_license_expected_only_when_chosen(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    _, _, checks = run_doctor(project, capfd)
    assert not has(checks, "WARN", "LICENSE")
    answers = project / ".copier-answers.yml"
    answers.write_text(answers.read_text(encoding="utf-8").replace("license: none", "license: MIT"),
                       encoding="utf-8", newline="\n")
    _, _, checks = run_doctor(project, capfd)
    assert has(checks, "WARN", "Optional project-owned file missing: LICENSE")


# AC-3: protocol and skills


def test_protocol_missing(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    (project / "docs" / "AGENT_PROTOCOL.md").unlink()
    code, _, checks = run_doctor(project, capfd)
    assert code == 1
    assert has(checks, "FAIL", "docs/AGENT_PROTOCOL.md is missing")


@pytest.mark.parametrize("name", doctor.SKILLS)
def test_skill_missing(name: str, project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    shutil.rmtree(project / ".agents" / "skills" / name)
    code, out, checks = run_doctor(project, capfd)
    assert code == 1
    assert has(checks, "FAIL", f"Malformed or incomplete skill: {name}")
    assert f".agents/skills/{name}/SKILL.md is missing" in out


@pytest.mark.parametrize("edit, expected", [
    (lambda t: t.replace("---\n", "", 1), "has no well-formed frontmatter"),
    (lambda t: re.sub(r"name: [^\n]+", "name: other", t, count=1), "expected {name!r}"),
    (lambda t: re.sub(r"description: .*", "description:", t, count=1), "has no description"),
    (lambda t: t.replace("disable-model-invocation: true\n", ""), "lacks disable-model-invocation: true"),
])
@pytest.mark.parametrize("name", ["review", "start-task"])
def test_skill_malformed(name: str, edit: object, expected: str, project: Path,
                         capfd: pytest.CaptureFixture[str]) -> None:
    path = project / ".agents" / "skills" / name / "SKILL.md"
    path.write_text(edit(path.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")  # type: ignore[operator]
    code, out, checks = run_doctor(project, capfd)
    assert code == 1
    assert has(checks, "FAIL", f"Malformed or incomplete skill: {name}")
    assert expected.format(name=name) in out


@pytest.mark.parametrize("path, expected", [
    ("accept/agents/openai.yaml", "accept/agents/openai.yaml is missing"),
    ("handoff/neutral/TASK.md", "handoff/neutral/TASK.md is missing"),
    ("resume/scripts/state.py", "resume/scripts/state.py is missing"),
    ("start-task/agents/openai.yaml", "start-task/agents/openai.yaml is missing"),
    ("start-task/references/interview.md", "start-task/references/interview.md is missing"),
])
def test_skill_file_missing(path: str, expected: str, project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    (project / ".agents" / "skills" / path).unlink()
    code, out, _ = run_doctor(project, capfd)
    assert code == 1
    assert expected in out


@pytest.mark.parametrize("policy", [
    "policy:\n  allow_implicit_invocation: true\n",
    "unrelated:\n  allow_implicit_invocation: false\n",
    "policy:\n  other:\n    allow_implicit_invocation: false\n",
    "allow_implicit_invocation: false\n",
])
@pytest.mark.parametrize("name", ["bootstrap", "start-task"])
def test_openai_yaml_policy(name: str, policy: str, project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    path = project / ".agents" / "skills" / name / "agents" / "openai.yaml"
    path.write_text(policy, encoding="utf-8", newline="\n")
    code, out, _ = run_doctor(project, capfd)
    assert code == 1
    assert "lacks allow_implicit_invocation: false" in out


@pytest.mark.parametrize("edit, expected", [
    (None, "is missing"),
    (lambda t: t.replace("description:", "description: changed"), "frontmatter differs"),
    (lambda t: re.sub(r"\.agents/skills/[^/]+/SKILL\.md", "elsewhere.md", t), "does not point to"),
])
@pytest.mark.parametrize("name", ["handoff", "start-task"])
def test_broken_pointer(name: str, edit: object, expected: str, project: Path,
                        capfd: pytest.CaptureFixture[str]) -> None:
    path = project / ".claude" / "skills" / name / "SKILL.md"
    if edit is None:
        path.unlink()
    else:
        path.write_text(edit(path.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")  # type: ignore[operator]
    code, out, checks = run_doctor(project, capfd)
    assert code == 1
    assert has(checks, "FAIL", f"Broken Claude pointer: {name}")
    assert expected in out


# AC-3: AGENTS.md and CLAUDE.md


def test_agents_md_protocol_line(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    path = project / "AGENTS.md"
    path.write_text(path.read_text(encoding="utf-8").replace(doctor.PROTOCOL_LINE + "\n", ""),
                    encoding="utf-8", newline="\n")
    code, out, checks = run_doctor(project, capfd)
    assert code == 1
    assert has(checks, "FAIL", "AGENTS.md does not reference the protocol")
    assert f"        {doctor.PROTOCOL_LINE}\n" in out


@pytest.mark.parametrize("line", doctor.CLAUDE_IMPORTS)
def test_claude_md_import(line: str, project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    path = project / "CLAUDE.md"
    path.write_text(path.read_text(encoding="utf-8").replace(line + "\n", ""), encoding="utf-8", newline="\n")
    code, out, checks = run_doctor(project, capfd)
    assert code == 1
    assert has(checks, "FAIL", f"CLAUDE.md does not import {line[1:]}")
    assert f"        {line}\n" in out


# AC-3: task files


def test_task_format_problem(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    start_task(project)
    path = project / "HANDOFF.md"
    path.write_text(path.read_text(encoding="utf-8").replace("## Completed", "## Done"),
                    encoding="utf-8", newline="\n")
    code, out, checks = run_doctor(project, capfd)
    assert code == 1
    assert has(checks, "FAIL", "break their format rules")
    assert "HANDOFF.md:" in out and "unexpected heading '## Done'" in out


def test_invalid_status(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    start_task(project, status="started")
    code, out, _ = run_doctor(project, capfd)
    assert code == 1
    assert "invalid Status: 'started'" in out


def test_neutral_not_byte_identical(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    path = project / "TASK.md"
    path.write_text(path.read_text(encoding="utf-8") + "\nextra\n", encoding="utf-8", newline="\n")
    code, out, checks = run_doctor(project, capfd)
    assert code == 0
    assert has(checks, "WARN", "TASK.md is neutral but not byte-identical to its neutral copy")
    assert "+extra" in out and "--- .agents/skills/handoff/neutral/TASK.md" in out


def test_neutral_with_header_values(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    path = project / "TASK.md"
    path.write_text(path.read_text(encoding="utf-8").replace("Tier:", "Tier: standard"),
                    encoding="utf-8", newline="\n")
    code, _, checks = run_doctor(project, capfd)
    assert code == 0
    assert has(checks, "WARN", "Status: none but non-empty header values: Tier")


@pytest.mark.parametrize("status", ["draft", "active"])
def test_tier_required(status: str, project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    start_task(project, status=status, tier="")
    code, _, checks = run_doctor(project, capfd)
    assert code == 1
    assert has(checks, "FAIL", f"TASK.md has Status: {status} but Tier: (empty)")


def test_active_standard_task_passes(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    start_task(project)
    code, out, checks = run_doctor(project, capfd)
    assert code == 0, out
    assert levels(checks, "WARN") == []
    assert has(checks, "INFO", "Recovery signals (state.py)")
    assert "Base commit resolves and is an ancestor of HEAD" in out


def test_base_commit_missing(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    start_task(project, base="")
    code, out, _ = run_doctor(project, capfd)
    assert code == 1
    assert "an active task needs a Base commit (ERRATA E-007)" in out


def test_base_commit_unresolvable(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    start_task(project, base="0123456789abcdef0123456789abcdef01234567")
    code, out, _ = run_doctor(project, capfd)
    assert code == 1
    assert "does not resolve to a commit" in out


def test_standard_task_id(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    start_task(project, task_id="T-1")
    code, _, checks = run_doctor(project, capfd)
    assert code == 0
    assert has(checks, "WARN", "An active standard task has a Task ID")


def test_formal_task_deferred(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    start_task(project, tier="formal")
    _, _, checks = run_doctor(project, capfd)
    assert has(checks, "INFO", "Formal-task checks arrive in Phase 2")


@pytest.mark.parametrize("neutral", ["TASK.md", "HANDOFF.md"])
def test_partial_neutral(neutral: str, project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    start_task(project, handoff_status="none" if neutral == "HANDOFF.md" else "in progress")
    if neutral == "TASK.md":
        shutil.copyfile(project / ".agents/skills/handoff/neutral/TASK.md", project / "TASK.md")
    _, _, checks = run_doctor(project, capfd)
    other = "HANDOFF.md" if neutral == "TASK.md" else "TASK.md"
    assert has(checks, "WARN", f"{neutral} is neutral but {other} is not")


def test_stale_handoff(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    start_task(project)
    (project / "feature.py").write_text("x = 1\n", encoding="utf-8")
    commit_all(project, "Add feature")
    _, _, checks = run_doctor(project, capfd)
    assert has(checks, "WARN", "HANDOFF.md is stale: 1 commit since the last handoff")


def test_recovery_signals_only_while_active(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    _, _, checks = run_doctor(project, capfd)
    assert not has(checks, "INFO", "Recovery signals")
    start_task(project, status="draft")
    _, _, checks = run_doctor(project, capfd)
    assert not has(checks, "INFO", "Recovery signals")


# AC-3: review


def test_review_outcome_missing(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    start_task(project)
    path = project / "HANDOFF.md"
    path.write_text(path.read_text(encoding="utf-8").replace("Outcome: none", ""), encoding="utf-8", newline="\n")
    code, out, checks = run_doctor(project, capfd)
    assert code == 1
    assert "'## Review' has no 'Outcome:' line" in out
    assert not has(checks, "PASS", "## Review has an Outcome: line")


def test_review_none(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    start_task(project)
    _, _, checks = run_doctor(project, capfd)
    assert ("INFO", "Review: none") in checks
    assert ("INFO", "Current review: none") in checks


def test_review_current_pass(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    start_task(project)
    record_review(project)
    _, _, checks = run_doctor(project, capfd)
    short = git(project, "rev-parse", "HEAD~1")[:7]
    assert ("INFO", f"Review: PASS (current) at {short}, 2026-10-19") in checks
    assert ("INFO", "Current review: PASS") in checks


def test_review_historical(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    start_task(project)
    record_review(project)
    (project / "feature.py").write_text("x = 2\n", encoding="utf-8")
    _, out, checks = run_doctor(project, capfd)
    assert has(checks, "INFO", "Review: PASS (historical) at")
    assert "invalidated by: 1 uncommitted change outside HANDOFF.md" in out
    assert ("INFO", "Current review: none") in checks
    lines = out.splitlines()
    first = next(i for i, line in enumerate(lines) if "Review: PASS (historical)" in line)
    assert "invalidated by:" in lines[first + 1] and "Current review: none" in lines[first + 2]


# AC-3: repository state


def make_conflict(project: Path) -> None:
    git(project, "switch", "--quiet", "-c", "other")
    (project / "README.md").write_text("other\n", encoding="utf-8")
    commit_all(project, "Other")
    git(project, "switch", "--quiet", "main")
    (project / "README.md").write_text("main\n", encoding="utf-8")
    commit_all(project, "Main")
    git(project, "merge", "--quiet", "other", check=False)


def test_merge_conflict(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    make_conflict(project)
    code, out, checks = run_doctor(project, capfd)
    assert code == 1
    assert has(checks, "FAIL", "Unmerged paths")
    assert has(checks, "FAIL", "Unresolved conflict markers")
    assert has(checks, "WARN", "A merge is in progress")
    assert "README.md:1:<<<<<<< HEAD" in out


def test_conflict_markers_committed(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    (project / "notes.md").write_text("a\n<<<<<<< HEAD\nb\n=======\nc\n>>>>>>> other\n", encoding="utf-8")
    code, _, checks = run_doctor(project, capfd)
    assert code == 1
    assert has(checks, "FAIL", "Unresolved conflict markers")
    assert not has(checks, "FAIL", "Unmerged paths")


def test_setext_heading_is_not_a_marker(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    (project / "notes.md").write_text("Title\n=======\n", encoding="utf-8")
    code, _, _ = run_doctor(project, capfd)
    assert code == 0


def test_rebase_in_progress(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    make_conflict(project)
    git(project, "merge", "--abort")
    git(project, "switch", "--quiet", "other")
    git(project, "rebase", "--quiet", "main", check=False)
    _, _, checks = run_doctor(project, capfd)
    assert has(checks, "WARN", "A rebase is in progress")


# AC-3: size budgets and ignore rules


def test_size_budgets(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    for name in ["AGENTS.md", "docs/AGENT_PROTOCOL.md"]:
        with (project / name).open("a", encoding="utf-8", newline="\n") as stream:
            stream.write("line\n" * 200)
    code, _, checks = run_doctor(project, capfd)
    assert code == 0
    assert has(checks, "WARN", "AGENTS.md has")
    assert has(checks, "WARN", "docs/AGENT_PROTOCOL.md has")


@pytest.mark.parametrize("rule", [".env", ".env.*", "!.env.example"])
def test_ignore_rules(rule: str, project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    path = project / ".gitignore"
    lines = path.read_text(encoding="utf-8").splitlines()
    lines.remove(rule)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    code, out, checks = run_doctor(project, capfd)
    assert code == 0
    assert has(checks, "WARN", "Secret-ignore rules missing")
    assert f"        {rule}\n" in out


@pytest.mark.parametrize("replacement", [".env.local", ".env.local\n.env.production"])
def test_ignore_rules_need_the_wildcard(replacement: str, project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    path = project / ".gitignore"
    text = path.read_text(encoding="utf-8")
    assert "\n.env.*\n" in text
    path.write_text(text.replace("\n.env.*\n", f"\n{replacement}\n"), encoding="utf-8", newline="\n")
    code, out, checks = run_doctor(project, capfd)
    assert code == 0
    assert has(checks, "WARN", "Secret-ignore rules missing")
    assert "        .env.*\n" in out
    assert out.count("        .env.*\n") == 1


# AC-3: default branch


def test_default_branch_unresolved(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    git(project, "branch", "--quiet", "-m", "main", "work")
    git(project, "config", "--global", "--unset", "init.defaultBranch")
    _, out, checks = run_doctor(project, capfd)
    assert has(checks, "WARN", "The default branch does not resolve")
    assert "git remote set-head <remote> --auto" in out


def test_default_branch_names_selected_remote(project: Path, env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    # Issue #46 (E-027): a project whose only remote is not origin.
    remote = env.remotes / "demo.git"
    git(env.remotes, "init", "--quiet", "--bare", "-b", "main", str(remote))
    git(project, "remote", "add", "upstream", str(remote))
    git(project, "push", "--quiet", "upstream", "main")
    _, out, checks = run_doctor(project, capfd)
    assert has(checks, "PASS", "Default branch: main (step 2: git ls-remote --symref upstream HEAD)")
    assert has(checks, "INFO", "`git remote set-head upstream --auto` would let step 1 work offline")
    assert "set-head origin" not in out


def test_default_branch_several_remotes_without_origin(project: Path, env: Env,
                                                       capfd: pytest.CaptureFixture[str]) -> None:
    for name in ["upstream", "fork"]:
        git(project, "remote", "add", name, str(env.remotes / f"{name}.git"))
    _, out, checks = run_doctor(project, capfd)
    assert has(checks, "WARN", "The default branch does not resolve")
    assert "git remote set-head <remote> --auto` for the remote that holds the default branch" in out
    assert "set-head origin" not in out


def test_default_branch_with_remote(env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    assert newproj("new", "demo", *options(), "--template-path", str(env.template)) == 0
    capfd.readouterr()
    _, _, checks = run_doctor(env.work / "demo", capfd)
    assert has(checks, "PASS", "Default branch: main (step 1: refs/remotes/origin/HEAD)")
    assert not has(checks, "INFO", "set-head")


# E-028: project facts


def edit_file(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new), encoding="utf-8", newline="\n")


def test_todo_and_skipped_items(env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    args = options(description="todo", build="skip", test="todo", commits="skip", formal_areas="skip")
    assert newproj("new", "demo", "--no-remote", *args, "--template-path", str(env.template)) == 0
    capfd.readouterr()
    project = env.work / "demo"
    code, out, checks = run_doctor(project, capfd)
    assert code == 0
    lines = (project / "AGENTS.md").read_text(encoding="utf-8").splitlines()
    number = lines.index("- Test: TODO: add the command, or none.") + 1
    warnings = [message for message in levels(checks, "WARN") if "TODO placeholder" in message]
    assert warnings == ["AGENTS.md:9 still has a TODO placeholder",
                        f"AGENTS.md:{number} still has a TODO placeholder",
                        "README.md:3 still has a TODO placeholder"]
    skipped = [message for message in levels(checks, "INFO") if message.startswith("Skipped")]
    assert skipped == [f"Skipped item still missing from AGENTS.md: {item}" for item in
                       ["build command", "who makes commits", "areas that always need extra care"]]

    edit_file(project / "AGENTS.md", "TODO: describe the project in one paragraph.", "A TODO list app.")
    edit_file(project / "README.md", "TODO: describe the project in one line.", "TODO list app.")
    edit_file(project / "AGENTS.md", "- Test: TODO: add the command, or none.", "- Test: `make test`\n- Build: none")
    edit_file(project / "AGENTS.md", "\n\n## Where", "\n- Commits: the user makes them.\n- Always formal tier: payments\n\n## Where")
    _, out, checks = run_doctor(project, capfd)
    assert "placeholder [" not in out and "Skipped" not in out
    assert has(checks, "PASS", "No TODO placeholders or skipped items left")


@pytest.mark.parametrize("key, name, line, filled", [
    ("commits", "AGENTS.md", "- Commits: made by the user.", True),
    ("commits", "AGENTS.md", "- The user makes every commit.", False),
    ("commits", "AGENTS.md", "- Always formal tier: anything the agent commits", False),
    ("commits", "AGENTS.md", "- Never commit secrets or credentials.", False),
    ("formal_areas", "AGENTS.md", "- Run: `make formal-proof`", False),
    ("formal_areas", "AGENTS.md", "- Always formal tier: commit signing", True),
    ("formal_areas", "AGENTS.md", "- Commits: agent, except formal tasks", False),
    ("run_command", "AGENTS.md", "- Run tests: `make test`", False),
    ("run_command", "AGENTS.md", "- **Run**: `make run`", True),
    ("run_command", "AGENTS.md", "- Run:", False),
    ("test_command", "AGENTS.md", "- Run tests: `make test`", True),
    ("test_command", "AGENTS.md", "- Test data: in fixtures/", False),
    ("build_command", "AGENTS.md", "- Build (release): `make`", True),
    ("build_command", "AGENTS.md", "- Build artifacts: in out/", False),
    ("lint_command", "AGENTS.md", "- Lint: `make lint`", True),
    ("lint_command", "AGENTS.md", "- Lint and format: none", True),
    ("test_command", "AGENTS.md", "- **Test:**", False),
    ("test_command", "AGENTS.md", "- **Test:** `make test`", True),
    ("commits", "AGENTS.md", "- **Commits:** the user makes them.", True),
    ("commits", "AGENTS.md", "- **Commits**:", False),
    ("commits", "AGENTS.md", "- Commits: <!-- decide who commits -->", False),
    ("run_command", "AGENTS.md", "- Run: <!-- later -->", False),
    ("run_command", "AGENTS.md", "- Run: `make run` <!-- or docker -->", True),
])
def test_filled_in_items_are_recognized(key: str, name: str, line: str, filled: bool) -> None:
    fact = next(fact for fact in facts.FACTS if fact.key == key)
    assert fact.find(name, f"# Demo\n\n{line}\n") is filled


@pytest.mark.parametrize("text, found", [
    ("Run: `make run`\n", True),
    ("- Commands\n  - Run: `make run`\n", True),
    ("- Run:\n  `make run`\n", True),
    ("- Run:\n  `echo 'Status: ready'`\n", True),
    ("Run:\nTest: `make test`\n", False),
    ("- Test: `grep '<!--' x`\n- Run: `make run`\n", True),
    ("```\n- Run: example\n```\n\n- Run: `make run`\n", True),
    ("## Run: the basics\n", False),
    ("<!-- - Run: x -->\n", False),
    ("```md\n- Run: example\n```\n", None),
    ("- Run:\n\n  ```sh\n  make run\n  ```\n", None),
    ("    - Run: example\n", None),
    ("> - Run: example\n", None),
    ("| Task | Command |\n|---|---|\n| Run | `make run` |\n", None),
    ("<ul><li>Run: make</li></ul>\n", None),
])
@pytest.mark.parametrize("newline", ["\n", "\r\n"])
def test_command_in_other_markdown_could_not_be_checked(text: str, found: bool | None, newline: str) -> None:
    fact = next(fact for fact in facts.FACTS if fact.key == "run_command")
    assert fact.find("AGENTS.md", f"# Demo\n\n{text}".replace("\n", newline)) is found


def test_doctor_warns_about_what_it_could_not_check(env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    args = options(run="skip", formal_areas="skip")
    assert newproj("new", "demo", "--no-remote", *args, "--template-path", str(env.template)) == 0
    capfd.readouterr()
    agents = env.work / "demo" / "AGENTS.md"
    edit_file(agents, "## Environment\n", "```\n- Run: example\n```\n\n- Always formal tier: payments\n\n## Environment\n")
    code, out, checks = run_doctor(env.work / "demo", capfd)
    assert code == 0
    assert has(checks, "WARN", "Could not check AGENTS.md for a skipped item: run command")
    assert out.count("skipped item: ") == 1 and "Skipped item" not in out and "No TODO placeholders" not in out


@pytest.mark.parametrize("text, described", [
    ("## Project\n\nName: `demo`\n\nThis file manager shows two panes.\n", True),
    ("## Project\n\nGuidelines for the Acme design system.\n\n## Commands\n", True),
    ("## Project\n\n### Purpose\n\nCounts words.\n", True),
    ("## Project\n\nName: `demo`\n\n## Commands\n\n- Test: `make test`\n", False),
    ("## Project\n\n\U0001f680\n", True),
    ("## Project\n\n  Name: `demo`\n\n## Commands\n", False),
    ("Counts words.\n\n## Commands\n", False),
    ("## Project Overview\n\nCounts words.\n", False),
    ("  ## Project ##\n\nName: `demo`\n\n  ## Commands\n\nUse make.\n", False),
    ("Project\n-------\n\nCounts words.\n", True),
    ("## Project\n\n- Name: `demo`\n- Counts words.\n", True),
    ("## Project\n\nName: `demo`\n\n> Counts words.\n\n## Commands\n", None),
    ("## Project\n\nName: `demo`\n\n## Commands\n\n```\nmake\n```\n", False),
    ("```\n## Project\n\nCounts words.\n```\n", False),
    ("<div>\n<h2>Project</h2>\n<p>Counts words.</p>\n</div>\n", None),
])
@pytest.mark.parametrize("newline", ["\n", "\r\n"])
def test_description_in_agents_file(text: str, described: bool | None, newline: str) -> None:
    text = f"# demo\n\nProject instructions for AI agents.\n\n{text}"
    assert facts.DESCRIPTION.find("AGENTS.md", text.replace("\n", newline)) is described


AGENTS_LINK = "Instructions for people and AI agents working on this project are in [`AGENTS.md`](AGENTS.md)."


@pytest.mark.parametrize("text, described", [
    ("", False),
    ("This file manager shows two panes.\n", True),
    ("A linter for AGENTS.md files.\n\n## Install\n", True),
    ("[![CI][ci-badge]][ci-url]\n", True),  # any text counts, by the user's decision
    (f"{AGENTS_LINK}\n", False),
    (f"Counts words.\n\n{AGENTS_LINK}\n", True),
    ("\U0001f680\n", True),
    ("```\n# install\n```\n", None),
    ("```\nmake\n```\n\nCounts words.\n", True),
    ("<p align=\"center\">Counts words.</p>\n\n## Install\n", None),
    ("<a href=\"u\"><img src=\"ci.svg\"></a>\n\n## Install\n", None),
    ("<h2>Install</h2>\n\nUse make.\n", False),
    ("TODO\n", False),
    ("**TODO:** describe the project.\n", False),
    ("TODO (the task tracker) exports JSON.\n", True),
    ("<div><h2>Install</h2></div>\n\nUse make.\n", None),
    ("[ci]: https://example.com\n", False),
    ("---\n\n## Install\n\nUse make.\n", False),
    ("Install\n-------\n\nUse make.\n", False),
    ("  ## Install\n\nUse make.\n", False),
    ("<!-- badges\n\nhere -->\n", False),
    ("  Install\n  ---\n\nUse make.\n", False),
    ("## About\n\nCounts words.\n", False),
])
@pytest.mark.parametrize("title", ["# App", "App\n===", "<h1 align=\"center\">App</h1>", "\ufeff# App",
                                   "---\ntitle: App\n---\n\n# App"])
@pytest.mark.parametrize("newline", ["\n", "\r\n"])
def test_description_in_readme(title: str, text: str, described: bool | None, newline: str) -> None:
    assert facts.DESCRIPTION.find("README.md", f"{title}\n\n{text}".replace("\n", newline)) is described


@pytest.mark.parametrize("line", [
    "**TODO:** describe the project.", "- **Run:** TODO: add the command.", "- __Run__: *TODO*", "* TODO: x",
    "> - Test: TODO", "> TODO: x", "- [ ] TODO: x", "## TODO", "<!-- TODO: x -->", "<!-- TODO -->", "# TODO(ann): x",
    "// TODO: x", "2. TODO", "TODO.", "- [x] TODO: x", "- [x] TODO", "<strong>TODO: x</strong>", "<b>TODO</b>",
    "- Run: make  # TODO(ann): x", "- Lint: TODO (remove if not applicable)",
    "- Build: `TODO`", "- **Test:** `TODO: add the test command`", "- Lint and format: `TODO(ann)`.",
    "- Run tests: `TODO`", "- Test: `` TODO: x ``", "- Build (release): `TODO`", "# TODO(ann) fix",
])
def test_markup_does_not_hide_a_placeholder(line: str) -> None:
    assert list(facts.placeholders(f"{line}\n")) == [(1, line)]


def test_text_between_rules_is_not_front_matter() -> None:
    text = "---\n\n# App\n\n> Counts words.\n\n---\n\n## Install\n"
    assert facts.DESCRIPTION.find("README.md", text) is None


def test_every_placeholder_in_a_line_is_reported() -> None:
    line = "TODO: document setup. TODO: document testing."
    assert list(facts.placeholders(f"{line}\n")) == [(1, line), (1, line)]


@pytest.mark.parametrize("line", ["A TODO list app.", "- Finds `TODO` comments", "`TODO:` marks a gap", "- TODOS: x",
                                  "- TODO_FILE: x", "Keep it as a TODO", "Syncs TODO (org-mode) files",
                                  "TODO (the task tracker) exports JSON.", "- Markers: `TODO`", "- Run: `TODO-check`",
                                  "- Lint: `grep -R 'TODO:' src`", "Finds ``TODO: x`` comments"])
def test_a_mention_is_not_a_placeholder(line: str) -> None:
    assert list(facts.placeholders(f"{line}\n")) == []


@pytest.mark.parametrize("newline", ["\n", "\r\n"])
def test_placeholders_in_code_examples_are_reported(newline: str) -> None:
    text = "```md\nTODO: call Alex\n```\n\n    ```\n\nTODO: one\n\n    ```\n"
    assert list(facts.placeholders(text.replace("\n", newline))) == [(2, "TODO: call Alex"), (7, "TODO: one")]


@pytest.mark.parametrize("key, name, label", [("description", "README.md", "description"),
                                              ("copyright_holder", "LICENSE", "copyright holder")])
def test_skipped_item_of_a_missing_file(key: str, name: str, label: str, project: Path,
                                        capfd: pytest.CaptureFixture[str]) -> None:
    answers = project / ".copier-answers.yml"
    text = re.sub(rf"(?m)^{key}:.*\n", "", answers.read_text(encoding="utf-8"))
    answers.write_text(f"{text}{key}: skip\n", encoding="utf-8")
    (project / name).unlink(missing_ok=True)
    _, _, checks = run_doctor(project, capfd)
    assert has(checks, "INFO", f"Skipped item still missing from {name}: {label}")


def test_placeholders_of_earlier_templates(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    old = ["TODO: describe the project in one paragraph.", "- Build: TODO",
           "- Lint and format: TODO (remove if not applicable)",
           "- TODO: areas that always count as formal tier for this project, if any."]
    (project / "AGENTS.md").write_text("\n".join([doctor.PROTOCOL_LINE, *old]) + "\n", encoding="utf-8")
    code, out, checks = run_doctor(project, capfd)
    assert code == 0
    assert [message.split()[0] for message in levels(checks, "WARN")] == [f"AGENTS.md:{n}" for n in range(2, 6)]
    for line in old:
        assert line in out


# AC-5: attribution


def test_hooks_path_not_set(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    git(project, "config", "--unset", "core.hooksPath")
    code, out, checks = run_doctor(project, capfd)
    assert code == 0
    assert has(checks, "WARN", "core.hooksPath is not set")
    assert "git config core.hooksPath .githooks" in out


def test_hook_missing(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    (project / ".githooks" / "commit-msg").unlink()
    _, out, checks = run_doctor(project, capfd)
    assert has(checks, "WARN", ".githooks/commit-msg is missing")
    assert "git checkout HEAD -- .githooks/commit-msg" in out


def test_attribution_in_history(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    (project / "a.txt").write_text("a\n", encoding="utf-8")
    commit_all(project, "Add a", "-m", "Co-Authored-By: Bot <bot@example.com>", "--no-verify")
    short = git(project, "rev-parse", "--short", "HEAD")
    code, out, checks = run_doctor(project, capfd)
    assert code == 0
    assert has(checks, "WARN", "AI attribution in the last 20 commits")
    assert f"{short}: Co-Authored-By:" in out


def test_attribution_beyond_last_20_commits(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    git(project, "commit", "--quiet", "--allow-empty", "--no-verify", "-m", "Old", "-m", "Co-authored-by: x")
    for number in range(20):
        git(project, "commit", "--quiet", "--allow-empty", "-m", f"Commit {number}")
    _, _, checks = run_doctor(project, capfd)
    assert has(checks, "PASS", "No AI attribution in the last 20 commits")


ATTRIBUTED = [
    "Co-Authored-By: Bot <bot@example.com>",
    "co-authored-by: bot",
    "  Co-authored-by: bot",
    "\U0001F916 Generated with [Some Tool](https://example.com)",
    "Generated with Some Tool",
    "\u00e9 Generated with Some Tool",
    "_generated with care",
]
CLEAN = [
    "Fix the parser",
    "Explain why co-authored-by: lines are rejected",
    "Code generated with care",
    "# Co-Authored-By: a Git comment line",
]


@pytest.mark.parametrize("line", ATTRIBUTED + CLEAN)
def test_hook_and_doctor_agree(line: str, project: Path) -> None:
    rejected = line in ATTRIBUTED
    (project / "a.txt").write_text(line + "\n", encoding="utf-8")
    git(project, "add", "a.txt")
    message = project.parent / "message.txt"
    message.write_text(f"Change\n\n{line}\n", encoding="utf-8", newline="\n")
    result = subprocess.run(["git", "commit", "--quiet", "--cleanup=verbatim", "-F", str(message)],
                            cwd=project, capture_output=True, text=True, check=False)
    assert (result.returncode != 0) == rejected, result.stderr
    if rejected:
        assert "commit-msg: remove the AI attribution line" in result.stderr
    stripped = "\n".join(l for l in f"Change\n\n{line}\n".splitlines() if not l.startswith("#"))
    assert bool(doctor.ATTRIBUTION.search(stripped)) == rejected


# AC-4: classification and exit code


def test_every_line_is_classified(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    (project / "AGENTS.md").unlink()
    code, out, checks = run_doctor(project, capfd)
    assert code == 1
    check_lines = [line for line in out.splitlines() if line.startswith("  ") and not line.startswith("        ")]
    assert len(check_lines) == len(checks) > 10
    summary = out.strip().splitlines()[-1]
    counts = {level: len(levels(checks, level)) for level in doctor.LEVELS}
    assert summary == ", ".join(f"{counts[level]} {level}" for level in doctor.LEVELS)


def test_doctor_path_must_exist(env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    assert newproj("doctor", str(env.tmp / "missing")) == 2


# AC-9: doctor uses the shared module


def test_doctor_uses_shared_module(project: Path, monkeypatch: pytest.MonkeyPatch,
                                   capfd: pytest.CaptureFixture[str]) -> None:
    start_task(project)
    record_review(project)
    called = set()
    for name in ["parse_task", "parse_handoff", "check", "review_invalidations", "history_signals",
                 "metadata_signals", "resolve_default_branch", "in_progress"]:
        original = getattr(state, name)

        def spy(*args: object, _name: str = name, _original: object = original, **kwargs: object) -> object:
            called.add(_name)
            return _original(*args, **kwargs)  # type: ignore[operator]

        monkeypatch.setattr(state, name, spy)
    run_doctor(project, capfd)
    assert called == {"parse_task", "parse_handoff", "check", "review_invalidations", "history_signals",
                      "metadata_signals", "resolve_default_branch", "in_progress"}
    source = Path(doctor.__file__).read_text(encoding="utf-8")
    for constant in ["## Status", "## Acceptance criteria", "refs/remotes/origin/HEAD", "ls-remote"]:
        assert constant not in source
