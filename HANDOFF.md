# Handoff

Last updated: 2027-01-01 by OMP/claude-opus-5-6
Branch: trim-workflow
Task: standard
Environment: Linux

## Status

complete

## Completed

- AC-1, AC-2: protocol of 516 words, and no workflow files for ordinary requests; the words given to `/implement` alone select its mode
- AC-3, AC-4: `template/.omp/config.yml`, and `template/.omp/RULES.md.jinja`, which includes the protocol
- AC-5, AC-9: `accept`, `handoff` (with resuming and `state.py`), and `bootstrap`, 2,172 words together; `docs/PROMPTS.md` removed
- AC-6, AC-7, AC-13: `omp/commands/implement.md`, `omp/agents/`, and `scripts/install_omp.py`
- AC-8: formats unchanged; the last v0.2.0 task files are a test fixture
- AC-10: doctor reports `.agents/skills/resume/SKILL.md` as the older workflow, once
- AC-11: E-029 and D-013; AC-12: tests updated, B12 and B13 removed with the `start-task` skill

## Current working area

- `template/`, `omp/`, `.omp/`
- `src/newproj/`, `scripts/`, `tests/`
- `AGENTS.md`, `.agents/skills/`, `.claude/skills/`, `.github/workflows/ci.yml`
- `docs/ERRATA.md`, `docs/DECISIONS.md`, `README.md`, `CHANGELOG.md`, `pyproject.toml`, `uv.lock`

## Validation

- PASS | uv run pytest | 714 passed, 12 skipped, covers AC-1, AC-5, AC-8 to AC-10, AC-12 | Linux | implementer
- PASS | omp skill list in a new project | accept, bootstrap, and handoff once each, no warnings, covers AC-3 | Linux, throwaway projects | implementer
- PASS | newproj doctor on a new project, and on projects made by the v0.1.0 and v0.2.0 code | new: no WARN or FAIL; older: one WARN for the workflow, next to the known TODO warnings of v0.1.0, covers AC-10 | Linux, throwaway projects | implementer
- PASS | claude -p and codex exec, one small request each | both listed the three skills under their own names; no workflow file changed, covers AC-2 and AC-3 | Linux, throwaway projects | implementer
- PASS | omp -p asked for a rule that only the protocol has, without opening files | answered by the main agent and by a subagent, covers AC-4 | Linux, throwaway projects | implementer
- PASS | omp -p --mode json "/implement <small request>", after the fix for the first review | implemented and reviewed; none of its 24 tool calls opened TASK.md or HANDOFF.md, no commit, covers AC-2 and AC-7 | Linux, throwaway projects | implementer
- PASS | omp -p "/implement plan ..." then confirmation, /implement in new sessions, /skill:accept | nothing written before the confirmation; review 1 FAIL (planted flaw), fix, review 2 PASS; one commit with only task files, whose message has the outcome and the model, covers AC-6, AC-7, AC-13 | Linux, throwaway projects | implementer
- PASS | omp -p "/implement plan ...", confirmation, /implement in a new session, after support for unconverted projects was removed | task branch created from main, one implementation commit, review 1 PASS and left uncommitted, no planning or review skill opened, covers AC-7 and AC-13 | Linux, throwaway projects | implementer
- PASS | omp -p /implement in a new session with three failed reviews recorded | stopped without a fourth review; "/implement task <instruction>" then fixed the finding and had one more, which passed, covers AC-7 | Linux, throwaway projects | implementer
- PASS | omp -p "I'm moving this to another tool; wrap up" with unfinished work on main, then /implement in a new session, after the same fix | task branch created, work finished, committed, and reviewed PASS, covers AC-5 and AC-7 | Linux, throwaway projects | implementer
- PASS | fixtures B9 and B11 with omp -p, B11 again after the fix for the second review | scripted checks pass; resumed at the right step, and wrote both files on a new task branch without a commit | Linux, throwaway projects | implementer
- PASS | git diff on docs/spec.md, docs/DECISIONS.md, docs/ERRATA.md | spec unchanged, the others only appended, covers AC-11 | Linux | implementer
- NOT RUN | CI on macOS and Windows | needs a push, which the user makes | none | implementer
- PASS | uv run pytest | 714 passed, 12 skipped; AC-1, AC-5, AC-8 to AC-10, AC-12 | Linux arm64 | reviewer
- PASS | omp -p --mode json /implement with an ordinary hello.txt request | byte-exact greeting, independent review, no workflow file access or changes, no commit; AC-2 | OMP 19.8.14, throwaway project | reviewer
- PASS | omp skill list; claude -p init slash_commands; codex app-server skills/list; ordinary edits with claude -p and codex exec | all three skills registered in each tool, no OMP warnings; both edits left task files untouched; AC-3 | OMP 19.8.14, Claude Code 2.1.358, Codex CLI 0.179.0, throwaway projects | reviewer
- PASS | cmp .omp/RULES.md docs/AGENT_PROTOCOL.md; omp -p with a main-agent and subagent rule quote | byte-identical files; both agents quoted the inherited data-instruction rule without opening the protocol; AC-4 | OMP 19.8.14, throwaway project | reviewer
- PASS | uv run python scripts/behavior.py setup and check B11; omp -p to stop and /implement to resume | stopped on a new task branch without a commit or a code edit; resumed there and reviewed PASS after the prescribed user-side commit; AC-5 | OMP 19.8.14, throwaway project | reviewer
- PASS | omp -p /implement plan; -c confirmation; fresh /implement; /skill:accept; local Git integration | waited for explicit confirmation; activation wrote the task on its branch without implementation or commit; ordinary fresh run carried it out. Replayed from a planted bad implementation with review first: FAIL, fix, PASS, then one bookkeeping commit naming PASS and the reviewer; AC-6, AC-13 | OMP 19.8.14, throwaway projects | reviewer
- PASS | uv run python scripts/install_omp.py --dest; diff -r against omp/; fresh omp -p /implement with three recorded reviews | installed copies matched; fresh session started no fourth reviewer; AC-7 | OMP 19.8.14, throwaway destination and project | reviewer
- FAIL | inspect omp -p --mode json /implement review dispatch on v0.1.0 | implementer read the project's legacy review skill and instructed the reviewer to follow it; AC-7 | OMP 19.8.14, project generated from v0.1.0 | reviewer
- PASS | v0.1.0 new; omp -p /implement plan and /implement; v0.1.0 /skill:accept; legacy state.py check | reviewed PASS after a user-side implementation commit, legacy accept staged neutral reset, local fast-forward and check passed; AC-14 | OMP 19.8.14, throwaway project from release code | reviewer
- PASS | newproj new and newproj doctor at HEAD and on v0.1.0/v0.2.0 projects; current state.py check on v0.2.0 files | no PROMPTS.md or doctor WARN/FAIL in the new project; one workflow warning per older version, plus existing v0.1.0 TODO warnings; no old-format violations; AC-8 to AC-10 | Linux, throwaway projects | reviewer
- PASS | uv run newproj --help; newproj adopt; uv run --no-project python scripts/sync_state.py and cmp | CLI help worked; adoption reported OMP files and bootstrap; state script copy matched its source | Linux, throwaway adoption and archive | reviewer
- PASS | git diff --check 330fb34...HEAD; compare protected docs and neutral files; wc -w on protocol and canonical skills | spec and neutral files unchanged, decisions and errata append-only from base; 516 protocol words and 2,172 skill words; AC-1, AC-5, AC-8, AC-11 | Linux | reviewer
- PASS | uv run --no-project --python 3.9 template/.agents/skills/handoff/scripts/state.py [check] --neutral-dir template/.agents/skills/handoff/neutral | report and check ran under CI's Python version and found no format violations | Linux arm64 | reviewer
- PASS | uv run --no-project template/.agents/skills/handoff/scripts/state.py check --neutral-dir template/.agents/skills/handoff/neutral | no violations | Linux arm64 | reviewer
- NOT RUN | GitHub Actions matrix on the reviewed HEAD | requires user push; local validation ran on Linux arm64 only | none | reviewer

## Review

Outcome: FAIL
Reviewer: OMP/openai-codex/gpt-6.2-sol, 2027-01-01
Reviewed at: 0e496c38ea2664f8a6afb3e2ec1c0539fefeda4e
Contract: c61f00b47b20a842d03b1ca40c87607109fc0600
Working tree clean at review: yes
Baseline: base-commit diff
Artifact coverage: complete
Validation provenance: reviewer-executed

- AC-1: VERIFIED | The 516-word protocol retains the required trust, approval, acceptance, shared-history, and verification rules.
- AC-2: VERIFIED | Protocol and quick mode prohibit workflow file access. The ordinary OMP edit and review left both files untouched and made no commit.
- AC-3: VERIFIED | OMP listed each project skill once without warnings. Claude Code's slash registry and Codex's skill registry listed all three by name.
- AC-4: VERIFIED | Rendered OMP rules match the protocol byte for byte. Main agent and subagent both quoted the rule on data instructions without opening it.
- AC-5: VERIFIED | Three canonical skills total 2,172 words. Live same-machine B11 created a task branch without a commit, and a fresh session continued the work on that branch through review.
- AC-6: VERIFIED | The planned greeting task was replayed from a planted bad implementation: review 1 FAIL, code fix, review 2 PASS, and acceptance. Git history has one bookkeeping commit; its message names PASS and the reviewing model.
- AC-7: UNSATISFIED | Installer output matched the repository files and a fresh session stopped at three recorded reviews. But the live v0.1.0 review read and delegated to the project's old review skill; see finding.
- AC-8: VERIFIED | Neutral files and format checks are unchanged. The active v0.2.0 compatibility fixture and a generated v0.2.0 project's files passed the current check.
- AC-9: VERIFIED | PROMPTS.md is deleted from the template and absent in a fresh render; the layout test excludes it.
- AC-10: VERIFIED | Fresh doctor reported zero WARN/FAIL. Each old release got one workflow WARN, not per-file skill warnings; v0.1.0's existing TODO warnings are separate.
- AC-11: VERIFIED | E-029 records the workflow and template changes and D-013 records the OMP layout. The frozen spec is unchanged; both logs are append-only against the base.
- AC-12: VERIFIED | Full suite: 714 passed and 12 skipped. The suite checks the requested budgets, three-skill layout, older task files, PROMPTS.md removal, and doctor behavior; removed skills' tests and fixtures are gone.
- AC-13: VERIFIED | `/implement plan` asked questions with recommendations, showed its criteria and waited. Confirmation activated the contract on the agreed branch with no implementation or commit. Bare `/implement` in a fresh session carried it out.
- AC-14: VERIFIED | The new `/implement` reviewed a v0.1.0 project after its user-side implementation commit. The legacy accept skill staged both neutral copies, and the local fast-forward and legacy state check passed.

Findings:
- P1 (blocking), `omp/commands/implement.md:16,83-85`: On an ordinary committed task in a v0.1.0 project, `/implement` opened `.agents/skills/review/SKILL.md` for its record format and explicitly assigned the reviewer to follow it. The review succeeded, but the executed workflow still used a project skill for reviewing, contrary to AC-7. Make the command and its reviewer definitions the sole planning and review procedures, including in older projects; only resolve the legacy state-script path and leave legacy acceptance alone.
- The previous same-computer handoff blocker did not reproduce: B11 created a task branch and resumed on it.
- The cross-platform CI matrix was not run on this HEAD; the user must push before the integration check. The two historical bookkeeping review commits of this task used the base workflow and are not evidence of the HEAD workflow.
- The user confirmed the criteria on 2027-01-01. The implementing model was OMP/anthropic/claude-opus-5-6; this independent review used OMP/openai-codex/gpt-6.2-sol.

## Exact next steps

1. Independent review of the whole change against the changed `TASK.md`. This task runs on the workflow of its base commit (`TASK.md`, Scope), and the `review` skill is removed here: read it with `git show 330fb34:template/.agents/skills/review/SKILL.md`. `state.py` is now at `template/.agents/skills/handoff/scripts/state.py`.
2. After a PASS, run `uv run python scripts/install_omp.py`, which replaces the installed `/implement` and reviewer agents.
3. The user pushes, waits for CI, and accepts.

## Blockers / open questions

- After the third review the user decided to drop support for projects that have not moved to the new workflow, and approved the change to AC-7 and the removal of AC-14. The user asked for this further review.
- The live runs used project copies of the command and the agents in `.omp/`, because the installed ones must not change before the review passes.
- The failed review in the tracked run was provoked with a planted flaw.

## Relevant decisions

- D-010 (development version between releases), D-013 (one source for the OMP files)
- E-029 (this change)
