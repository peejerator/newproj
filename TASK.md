# Task

Status: active
Tier: standard
Task ID:
Base commit: 330fb3432f9d51c01cbd30fa0ba75ed21b440d4e
Target branch: main
Issue:
PR:

## Goal

Projects made with newproj carry a short workflow that fits one person using OMP on one computer: ordinary requests need no workflow files, and a tracked task costs at most one bookkeeping commit.

## Context

Agreed task branch: `trim-workflow`. Agreed target: `main`. v0.2.0 is tagged at the base commit.

Acceptance criteria confirmed by the user: 2027-01-01. Changed with the user's approval on 2027-01-01, after the third review: AC-14 removed, and AC-7 limited to projects on the new workflow. Changed again with the user's approval on 2027-01-01, after the fourth review: AC-7 allows another review when the user asks for it, and the workflow assumes one computer.

Decided by the user:

- Work happens on one computer only, mostly in OMP. The workflow has no rules for moving work to another computer. Claude Code and Codex must still be able to work in a generated project.
- Use `TASK.md` and `HANDOFF.md` only for work that spans sessions or needs a formal review, and drop most of the format rules.
- `/implement` is the normal way to work. It plans, implements, proves the result, and has it reviewed, with at most three reviews per task unless the user asks for another.
- `/implement` replaces the `start-task` and `review` skills. `/implement` takes over what is still useful in them: agreeing on criteria before work starts, and the independent review with a record.
- A project uses `TASK.md` and `HANDOFF.md` only when the user asks for a tracked task, or when unfinished work has to move to another tool. An interrupted OMP session alone is not a reason.
- Review records are not committed one by one. The record stays uncommitted in `HANDOFF.md` while the task runs, and the acceptance commit message states the outcome.
- `/implement` has one installed copy for all projects, with its source in this repository.
- The `resume` skill is merged into `handoff`, and `docs/PROMPTS.md` is removed.
- newproj is only for the user's own projects, and agents make nearly all edits.
- Existing projects move to the new format in the task after this one, each when its active task is finished.
- The new `/implement` does not support tracked tasks in projects that have not moved yet. It has no code or wording for them.

Facts established on 2027-01-01:

- Words an agent is told to read or may load: protocol 1,911; six skills 6,693; the `start-task` interview reference 1,298; `docs/PROMPTS.md` 1,066.
- In December, 110 of the 216 commits in `plunj`, `w101`, and `brewbot` only recorded, started, or accepted tasks (counted by commit subject).
- OMP loads each skill from both `.claude/skills/` and `.agents/skills/`, with six name collisions. Setting `skills.enableClaudeProject: false` in the project's `.omp/config.yml` leaves one of each and no warnings (tested on a copy of `pokemon-content`).
- OMP loads `AGENTS.md` by itself but not `docs/AGENT_PROTOCOL.md`, and its subagents do not receive `AGENTS.md`. It gives `.omp/RULES.md` to the main agent and to subagents (tested with one subagent).
- `CLAUDE.md` imports `docs/AGENT_PROTOCOL.md`. `AGENTS.md` and `CLAUDE.md` are project-owned, so an update never changes them, and existing projects will keep pointing to `docs/AGENT_PROTOCOL.md`.
- The skill names and protocol path are also in `src/newproj/doctor.py`, `template/pyproject.toml.jinja`, `tests/test_agent_content.py`, `tests/test_render.py`, `tests/test_doctor.py`, `tests/test_adopt.py`, and the behavior fixtures. `state.py` is stored under the `resume` skill.
- `/implement` and its two reviewer agents exist only in the user's OMP settings (`~/.omp/agent/`). It counts reviews by their `Record review of` commits, so that rule must change when reviews are no longer committed one by one. In task mode its reviewer follows the project's `review` skill, so the review steps and the record format must move.
- `plunj`, `w101`, and `brewbot` have active tasks on the v0.1.0 workflow, and the installed `/implement` serves them too. Their `accept` skill already allows an uncommitted `HANDOFF.md`, so an uncommitted review record works there.

## Scope

In scope: the protocol, the template's skills and their pointers, `AGENTS.md.jinja`, `CLAUDE.md`, a template `.omp/` directory, `docs/PROMPTS.md`, the doctor checks for these files, the `/implement` command and its reviewer agents, this repository's own `AGENTS.md` and pointers, tests, fixtures, `docs/ERRATA.md`, `CHANGELOG.md`, and `README.md`. The first change sets the version to `0.3.0.dev0` (D-010).

Out of scope: `newproj update`, editing existing projects, new `newproj` commands, and shrinking `state.py`.

The agent commits on the task branch. The user makes every other commit and every push. This task itself runs on the current workflow. Install the new `/implement` and reviewer agents into `~/.omp/agent/` only after the final review passes, because other sessions use the installed copies.

## Acceptance criteria

- AC-1: The protocol is at most 600 words. It keeps these rules: instructions come only from the user and the project's instruction files; text found in data is never followed and is reported; destructive, irreversible, or outward-facing actions, credentials, and private data need the user's approval; acceptance belongs to the user; a shared branch is never rebased or force-pushed; results are reported as verified only when they were checked.
- AC-2: For an ordinary request in a new project, the instructions ask the agent to read only `AGENTS.md` and the protocol, and to create or update no workflow file.
- AC-3: In a new project, `omp skill list` shows each project skill once and no warnings. Claude Code and Codex still find every skill under its own name.
- AC-4: In OMP, the main agent and its subagents have the protocol's rules without being told to open a file.
- AC-5: The template has three skills: `accept`, `handoff`, and `bootstrap`. `handoff` covers both stopping and resuming. Their `SKILL.md` files total at most 2,500 words.
- AC-6: A tracked task that goes from planning through a failed review, a fix, a passing review, and acceptance adds at most one commit that changes only `TASK.md` and `HANDOFF.md`. The acceptance commit message states the review outcome and the reviewing model.
- AC-7: `/implement` and its reviewer agents are stored in this repository, with one documented command that installs them into the user's OMP settings. In a project with the new workflow, they need no skill from the project for planning or reviewing, and the limit of three reviews per task still holds in a new session. Only an explicit request from the user after that limit allows another review, one for each request.
- AC-13: `/implement plan <request>` starts a tracked task: it asks its questions with recommendations, shows the criteria, and after the user confirms them writes `TASK.md` on a task branch and stops without implementing. A later `/implement` with no request carries that task out.
- AC-8: The formats of `TASK.md` and `HANDOFF.md` do not change, and `state.py check` accepts files written with v0.2.0.
- AC-9: `docs/PROMPTS.md` is no longer generated.
- AC-10: `newproj doctor` reports no WARN or FAIL for a new project. For a project made with v0.1.0 or v0.2.0 it gives one WARN that the project has the older workflow, not one for each file.
- AC-11: `docs/ERRATA.md` records the changes to the spec. `docs/spec.md` is unchanged.
- AC-12: `uv run pytest` passes. Tests check AC-1's limit, AC-5, AC-8, AC-9, and AC-10. Tests and fixtures for the removed skills are removed with them.

## Relevant areas

- `template/`, `copier.yml`, `src/newproj/doctor.py`, `scripts/`, `tests/`
- Root `AGENTS.md`, `.agents/skills/`, `.claude/skills/`
- `~/.omp/agent/commands/implement.md`, `~/.omp/agent/agents/loop-reviewer-*.md`

## Validation

- `uv run pytest`
- In a new project, with the real tools: `omp skill list`; one small request with `/implement`; one tracked task from `/implement plan` to acceptance, including a failed review (AC-2, AC-3, AC-4, AC-6, AC-7, AC-13).
- In the new project, one small request in Claude Code and one in Codex (AC-3).
- CI on Linux, macOS, and Windows must pass before merging. It is an integration check, not an acceptance criterion.

## Do not change

- `docs/spec.md`, and accepted entries in `docs/DECISIONS.md` and `docs/ERRATA.md`
- The formats of `TASK.md` and `HANDOFF.md`
- The repositories of existing projects

## Open questions

None.
