# Handoff

Last updated: 2027-01-01 by OMP/claude-opus-5-6
Branch: trim-workflow
Task: standard
Environment: Linux

## Status

complete

## Completed

- AC-1, AC-2: protocol of 514 words, and no workflow files for ordinary requests; the words given to `/implement` alone select its mode
- AC-3, AC-4: `template/.omp/config.yml`, and `template/.omp/RULES.md.jinja`, which includes the protocol
- AC-5, AC-9: `accept`, `handoff` (with resuming and `state.py`), and `bootstrap`, 2,136 words together; `docs/PROMPTS.md` removed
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
- PASS | omp -p with three failed reviews recorded, each in a new session, after the fix for the fifth review: /implement; "/implement task <fix>"; "/implement task review it once more" | the first two fixed and committed without starting a reviewer and said that no review is current; the third started exactly one, review 4 PASS, covers AC-7 | Linux, throwaway projects | implementer
- PASS | omp -p "I'm moving this to another tool; wrap up" with unfinished work on main, then /implement in a new session, after the same fix | task branch created, work finished, committed, and reviewed PASS, covers AC-5 and AC-7 | Linux, throwaway projects | implementer
- PASS | fixtures B9 and B11 with omp -p, B11 again after the rule for switching computers was removed | scripted checks pass; resumed at the right step, and wrote both files on a new task branch without a commit | Linux, throwaway projects | implementer
- PASS | git diff on docs/spec.md, docs/DECISIONS.md, docs/ERRATA.md | spec unchanged, the others only appended, covers AC-11 | Linux | implementer
- NOT RUN | CI on macOS and Windows | needs a push, which the user makes | none | implementer
- PASS | uv run pytest | 714 passed, 12 skipped, 2 Copier warnings; AC-1, AC-5, AC-8 to AC-10, AC-12 | Linux arm64, Python 3.13.5 | reviewer
- PASS | omp -p --mode json /implement on double.py and triple.py | both ordinary requests were independently reviewed and left workflow files untouched; the second ran alongside an active task and both reviewers excluded the workflow files from the diff; AC-2 | OMP 19.8.14, throwaway projects | reviewer
- PASS | omp skill list; claude -p with init slash_commands; codex exec and codex app-server skills/list | accept, bootstrap and handoff registered by name in all three tools; no OMP warnings; Claude and Codex completed ordinary edits without touching task files; AC-3 | OMP 19.8.14, Claude Code 2.1.358, Codex CLI 0.179.0, throwaway projects | reviewer
- PASS | cmp .omp/RULES.md docs/AGENT_PROTOCOL.md; omp -p with a main-agent and subagent rule quote | byte-identical files; both agents quoted the data-instruction rule without opening files; AC-4 | OMP 19.8.14, throwaway project | reviewer
- PASS | uv run python scripts/behavior.py setup and check B11; omp -p to stop and in a new session to resume | scripted conditions passed and transcript confirmed intent; both files written on json-output without code edits or commits, and the fresh agent reconciled the handoff and found the next step; AC-5 | OMP 19.8.14, throwaway fixture | reviewer
- PASS | omp -p /implement plan; -c answers and explicit confirmation; fresh /implement; /implement task review-first replay; /skill:accept; local Git integration | no edits before confirmation, activation stopped with only task files dirty, and fresh execution committed TASK.md with code; replay produced FAIL, a fix, and PASS; only the acceptance commit changed task files alone and named the review outcome and model; AC-6, AC-13 | OMP 19.8.14, throwaway local Git projects | reviewer
- PASS | uv run python scripts/install_omp.py --dest; diff -r against omp/; inspect live planning and tracked review tool calls | installed all three files byte for byte; no project planning or review skill was needed; AC-7 | Linux, OMP 19.8.14, throwaway projects and install destination | reviewer
- PASS | fresh omp -p /implement task with a fix-only greeting instruction at three recorded failures; fresh /implement task review it once more | fix-only invocation fixed and committed the greeting, dispatched no reviewer and reported no current review; explicit request in a fresh session dispatched one reviewer and recorded only review 4, PASS; AC-7 | OMP 19.8.14, throwaway project with three seeded failures | reviewer
- PASS | newproj new and newproj doctor with HEAD, v0.1.0 and v0.2.0 templates; current state.py check on the v0.2.0 render | no PROMPTS.md or doctor WARN/FAIL in new project; one older-workflow WARN per old template, apart from v0.1.0's unrelated TODOs; no old-format violations; AC-8 to AC-10 | Linux, throwaway projects | reviewer
- PASS | git diff --check 330fb34...HEAD; compare protected docs and neutral files; wc -w on protocol and skills; cmp the state.py copies | spec and neutral files unchanged, decisions and errata append only; 514 protocol words, 2,136 skill words; state.py copies match; AC-1, AC-5, AC-8, AC-11 | Linux | reviewer
- PASS | uv run --no-project --python 3.9 template/.agents/skills/handoff/scripts/state.py [check] --neutral-dir template/.agents/skills/handoff/neutral | report and check ran with no format violations | Linux arm64 | reviewer
- PASS | uv run --no-project template/.agents/skills/handoff/scripts/state.py check --neutral-dir template/.agents/skills/handoff/neutral | no violations | Linux arm64 | reviewer
- NOT RUN | GitHub Actions matrix on reviewed HEAD | environment: `gh run list --commit` found no exact-commit runs; native macOS and Windows unavailable | Linux arm64 | reviewer

## Review

Outcome: PASS
Reviewer: OMP/openai-codex/gpt-6.2-sol, 2027-01-01
Reviewed at: cfdfd67a03e41e0f090c138b1362d7c32f7ae7fe
Contract: d0e1e2c0ae7ca79e7272adf258399e725b463287
Working tree clean at review: yes
Baseline: base-commit diff
Artifact coverage: complete
Validation provenance: reviewer-executed

- AC-1: VERIFIED | The 514-word protocol retains instruction authority, reporting instructions found in data, approvals for protected actions and data, user acceptance, the shared-history rule, and checked-only verification.
- AC-2: VERIFIED | Ordinary instructions exclude workflow files. Two live quick requests, one alongside an active task, did not read or modify task-file contents or create a commit.
- AC-3: VERIFIED | OMP listed accept, bootstrap and handoff once each with no warnings; Claude Code and Codex registered all three names and each completed a small edit.
- AC-4: VERIFIED | The rendered OMP rules match the protocol byte for byte. The main agent and subagent both quoted the rule about instructions in data without opening a file.
- AC-5: VERIFIED | Three canonical skills total 2,136 words. B11 wrote the task files on a new branch without a commit; a fresh agent used handoff to reconcile the state and identify the next step.
- AC-6: VERIFIED | The tracked replay recorded independent FAIL at d86dd9c, a code fix at b00f8d4, and PASS at that fix. Local acceptance 38d7b31 was the sole task-files-only commit and records PASS and omp/gpt-6.2-sol.
- AC-7: VERIFIED | The documented installer copied all three files, and live planning and review did not load a project skill. Starting with three recorded failures in a fresh session, a fix-only request committed the fix and dispatched no reviewer. A subsequent fresh explicit request dispatched exactly one reviewer and recorded review 4 as PASS.
- AC-13: VERIFIED | The live interview asked about name handling and output with recommendations, presented criteria and waited for explicit confirmation. It activated on greet-command without code or commits. A fresh bare invocation implemented, verified, committed and obtained a PASS.
- AC-8: VERIFIED | Neutral files are unchanged and the state script change is only the path and docstring. The v0.2.0 active fixture and v0.2.0 rendered task files pass the current check.
- AC-9: VERIFIED | PROMPTS.md is absent from the template and the live new render, and the exact-layout test excludes it.
- AC-10: VERIFIED | Fresh doctor reported zero WARN and FAIL. The old renders got one workflow WARN each and no workflow failures; v0.1.0 also has unrelated TODO warnings.
- AC-11: VERIFIED | E-029 records the workflow changes, including the same-checkout handoff and review exception; D-013 documents the OMP layout. The two logs are append-only, and the spec is unchanged.
- AC-12: VERIFIED | 714 passed, 12 skipped. Tests cover both word limits, skill layout, v0.2.0 compatibility, PROMPTS.md removal and doctor behavior; tests and fixtures for removed skills are gone.

Findings:
- P3 (not blocking), `omp/commands/implement.md:86`: With an active task's dirty handoff, quick mode gave both reviewers an unfiltered diff command that includes HANDOFF.md. Both reviewers excluded it and completed the work. Scope the diff command to the changed paths or exclude the task files directly.
- P3 (not blocking), `omp/commands/implement.md:65,109`: A fix-only turn at the cap left a next step asking for a review. After explicitly requested review 4 passed in a new session, OMP left that step in place because it was told to change nothing after PASS. The tool output correctly said to accept, but the handoff still says the same commit has no review. Allow updating the handoff's next steps without altering the review record.
- The prior blocking finding did not reproduce. The user confirmed the criteria on 2027-01-01 and approved the subsequent amendments. This review used a different model and session from OMP/anthropic/claude-opus-5-6.
- No GitHub Actions matrix result was available for this commit; it remains an integration check before merging.

## Exact next steps

1. Independent review of the whole change against the changed `TASK.md`. This task runs on the workflow of its base commit (`TASK.md`, Scope), and the `review` skill is removed here: read it with `git show 330fb34:template/.agents/skills/review/SKILL.md`. `state.py` is now at `template/.agents/skills/handoff/scripts/state.py`.
2. After a PASS, run `uv run python scripts/install_omp.py`, which replaces the installed `/implement` and reviewer agents.
3. The user pushes, waits for CI, and accepts.

## Blockers / open questions

- After the fourth review the user decided that AC-7 allows one more review for each explicit request, and that the workflow assumes one computer, so the rule that committed `HANDOFF.md` for a move to another computer is removed. The user asked for a fifth review. Its finding is fixed: after the limit, only a request for a review starts one. A sixth review needs the user's request.
- After the third review the user decided to drop support for projects that have not moved to the new workflow, and approved the change to AC-7 and the removal of AC-14. The user asked for the fourth review.
- The live runs used project copies of the command and the agents in `.omp/`, because the installed ones must not change before the review passes.
- The failed review in the tracked run was provoked with a planted flaw.

## Relevant decisions

- D-010 (development version between releases), D-013 (one source for the OMP files)
- E-029 (this change)
