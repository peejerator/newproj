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
    assert has(checks, "PASS", "the 3 skills, and their pointers")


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
@pytest.mark.parametrize("name", ["accept", "bootstrap"])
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
    ("handoff/scripts/state.py", "handoff/scripts/state.py is missing"),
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
@pytest.mark.parametrize("name", ["accept", "bootstrap"])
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
@pytest.mark.parametrize("name", ["handoff", "accept"])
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


# E-029: the OMP files, and projects with the older workflow


@pytest.mark.parametrize("name", [".omp/RULES.md", ".omp/config.yml"])
def test_omp_file_missing(name: str, project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    (project / name).unlink()
    code, _, checks = run_doctor(project, capfd)
    assert code == 1
    assert has(checks, "FAIL", f"{name} is missing")


def test_omp_rules_differ(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    with (project / ".omp/RULES.md").open("a", encoding="utf-8", newline="\n") as stream:
        stream.write("- One more rule.\n")
    code, _, checks = run_doctor(project, capfd)
    assert code == 1
    assert has(checks, "FAIL", ".omp/RULES.md differs from docs/AGENT_PROTOCOL.md")


def test_older_workflow_is_one_warning(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    """The layout of v0.1.0 and v0.2.0, whose skill files and pointers were the same."""
    shutil.rmtree(project / ".omp")
    for base in [".agents", ".claude"]:
        for name in ["resume", "start-task", "review"]:
            path = project / base / "skills" / name / "SKILL.md"
            path.parent.mkdir(parents=True)
            path.write_text("older\n", encoding="utf-8", newline="\n")
    shutil.move(project / ".agents/skills/handoff/scripts", project / ".agents/skills/resume/scripts")
    (project / "docs/PROMPTS.md").write_text("# Prompts\n", encoding="utf-8", newline="\n")
    commit_all(project)
    code, out, checks = run_doctor(project, capfd)
    assert code == 0, out
    assert levels(checks, "WARN") == ["The project has the older workflow of newproj v0.1.0 or v0.2.0"]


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


def test_uncommitted_handoff_is_not_stale(project: Path, capfd: pytest.CaptureFixture[str]) -> None:
    # E-029: HANDOFF.md stays uncommitted while the implementation is committed.
    start_task(project, commit=False)
    (project / "feature.py").write_text("x = 1\n", encoding="utf-8")
    git(project, "add", "TASK.md", "feature.py")
    git(project, "commit", "--quiet", "-m", "Add feature")
    _, out, checks = run_doctor(project, capfd)
    assert levels(checks, "WARN") == [], out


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
    for name in ["AGENTS.md", "docs/AGENT_PROTOCOL.md", ".omp/RULES.md"]:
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
    assert "placeholder [" not in out and "Skipped" not in out and "Not in the standard" not in out
    assert has(checks, "PASS", "The project facts are in the standard format")


@pytest.mark.parametrize("key, line, present", [
    ("run_command", "- Run: `make run`", True), ("run_command", "- Run: none", True),
    ("run_command", "- Run:", False), ("run_command", "Run: `make run`", False),
    ("run_command", "- Run the app: `make run`", False), ("run_command", "  - Run: `make run`", False),
    ("lint_command", "- Lint and format: `make lint`", True), ("lint_command", "- Lint: `make lint`", True),
    ("lint_command", "- Format: `make format`", False),
    ("commits", "- Commits: the user makes them.", True), ("commits", "- The user makes every commit.", False),
    ("formal_areas", "- Always formal tier: payments", True),
])
@pytest.mark.parametrize("newline", ["\n", "\r\n"])
def test_labeled_facts_in_the_standard_format(key: str, line: str, present: bool, newline: str) -> None:
    fact = next(fact for fact in facts.FACTS if fact.key == key)
    assert fact.missing("AGENTS.md", f"# Demo\n\n{line}\n".replace("\n", newline)) != present


AGENTS_START = "# demo\n\nProject instructions for AI agents.\n\n"


@pytest.mark.parametrize("name, text, present", [
    ("AGENTS.md", AGENTS_START + "## Project\n\nName: `demo`\n\nCounts words.\n\n## Commands\n", True),
    ("AGENTS.md", AGENTS_START + "## Project\n\nName: `demo`\n\n## Commands\n\nUse make.\n", False),
    ("AGENTS.md", AGENTS_START + "## Project\n\nName: `demo`\n\nTODO: describe the project.\n", False),
    ("AGENTS.md", AGENTS_START, False),
    ("README.md", "# demo\n\nCounts words.\n\n## Install\n", True),
    ("README.md", f"# demo\n\n{facts.AGENTS_LINK}\n\n## Install\n\nUse make.\n", False),
    ("README.md", "# demo\n\nTODO\n", False),
])
@pytest.mark.parametrize("newline", ["\n", "\r\n"])
def test_description_in_the_standard_format(name: str, text: str, present: bool, newline: str) -> None:
    assert facts.DESCRIPTION.missing(name, text.replace("\n", newline)) != present


def test_facts_an_agent_reworded_are_reported(env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    args = options(run="make run", formal_areas="none")
    assert newproj("new", "demo", "--no-remote", *args, "--template-path", str(env.template)) == 0
    capfd.readouterr()
    project = env.work / "demo"
    assert has(run_doctor(project, capfd)[2], "PASS", "The project facts are in the standard format")
    edit_file(project / "AGENTS.md", "- Run: `make run`", "Start it with `make run`.")
    code, out, checks = run_doctor(project, capfd)
    assert code == 0
    assert [message for message in levels(checks, "INFO") if "standard format" in message] == [
        "Not in the standard format in AGENTS.md: run command"]
    assert "Standard format: - Run: `<command>`, or none" in out


def test_skipped_item_marked_todo_later_is_still_missing(env: Env, capfd: pytest.CaptureFixture[str]) -> None:
    args = options(run="skip", test="todo")
    assert newproj("new", "demo", "--no-remote", *args, "--template-path", str(env.template)) == 0
    capfd.readouterr()
    edit_file(env.work / "demo" / "AGENTS.md", "- Test: TODO", "- Run: TODO: add the command.\n- Test: TODO")
    _, _, checks = run_doctor(env.work / "demo", capfd)
    assert len([message for message in levels(checks, "WARN") if "TODO placeholder" in message]) == 2
    assert [message for message in levels(checks, "INFO") if message.startswith(("Skipped item", "Not in"))] == [
        "Skipped item still missing from AGENTS.md: run command"]


@pytest.mark.parametrize("line, placeholder", [
    ("TODO", True), ("TODO: x", True), ("- TODO: x", True), ("- Run: TODO", True), ("- Commits: TODO: say who.", True),
    ("- Lint and format: TODO (remove if not applicable)", True), ("Copyright (c) TODO: name the holder", True),
    ("A TODO list app.", False), ("Searches for TODO: comments.", False), ("TODO list app.", False),
    ("- Lint: `grep -R 'TODO:' src`", False), ("- Finds `TODO` comments", False),
])
def test_placeholders_in_the_standard_format(line: str, placeholder: bool) -> None:
    assert list(facts.placeholders(f"# Demo\n{line}\n")) == ([(2, line)] if placeholder else [])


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
