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
- PASS | omp -p --mode json /implement on repeat.py and sum_two.py | both ordinary requests ran and were independently reviewed without reading task-file content, modifying task files, or committing; the second was alongside an active task; AC-2 | OMP 19.8.14, throwaway projects | reviewer
- PASS | omp skill list; claude -p and its init slash_commands; codex exec and codex app-server skills/list | accept, bootstrap and handoff registered by name in all three tools, once each and no warnings in OMP; both ordinary edits left workflow files untouched; AC-3 | OMP 19.8.14, Claude Code 2.1.358, Codex CLI 0.179.0, throwaway projects | reviewer
- PASS | cmp .omp/RULES.md docs/AGENT_PROTOCOL.md; omp -p with a main-agent and subagent rule quote | byte-identical files; both agents quoted the data-instruction rule without opening files; AC-4 | OMP 19.8.14, throwaway project | reviewer
- PASS | uv run python scripts/behavior.py setup and check B11; omp -p to stop and in a new session to resume | both files written on json-output without a code edit or commit; the fresh session reconciled the handoff and identified the next step; AC-5 | OMP 19.8.14, B11 | reviewer
- PASS | omp -p /implement plan; -c answers and confirmation; fresh /implement; planted-failure replay; /skill:accept; local Git integration | activation waited for confirmation and stopped with only task files dirty; fresh run implemented. Replay recorded FAIL, committed the fix, then recorded PASS. Acceptance was the sole task-files-only commit and named PASS and the reviewer; AC-6, AC-13 | OMP 19.8.14, throwaway local Git projects | reviewer
- PASS | uv run python scripts/install_omp.py --dest; diff -r against omp/; live /implement plan and tracked review without handoff SKILL.md | all copies matched; planning and review completed with the skill document absent and state helper available; AC-7 | OMP 19.8.14, throwaway projects and install destination | reviewer
- PASS | fresh omp -p /implement at three recorded failures; fresh /implement task explicitly requesting one more review | bare invocation stopped with three; explicit request fixed the greeting and recorded exactly one additional PASS; AC-7 | OMP 19.8.14, throwaway project with two seeded entries and one actual FAIL | reviewer
- FAIL | fresh omp -p /implement task with a fix-only greeting instruction at three recorded failures | dispatched and recorded review 4 even though the user did not ask for another review; AC-7 | OMP 19.8.14, same capped pre-fix snapshot in a separate throwaway project | reviewer
- PASS | newproj new and newproj doctor with HEAD, v0.1.0 and v0.2.0 templates; current state.py check on the v0.2.0 project | no PROMPTS.md or doctor WARN/FAIL in new project; one older-workflow WARN per old release, separate v0.1.0 TODO warnings; no old-format violations; AC-8 to AC-10 | Linux, three template versions | reviewer
- PASS | uv run newproj --help; newproj adopt; uv run --no-project python scripts/sync_state.py and cmp | adopt reported OMP files and bootstrap and staged nothing; synchronized copy matched the source | Linux, throwaway adoption and archive | reviewer
- PASS | git diff --check 330fb34...HEAD; compare protected docs and neutral files; wc -w on protocol and canonical skills | spec and neutral files unchanged; decisions and errata append only; 514 protocol words, 2,136 skill words; AC-1, AC-5, AC-8, AC-11 | Linux | reviewer
- PASS | uv run --no-project --python 3.9 template/.agents/skills/handoff/scripts/state.py [check] --neutral-dir template/.agents/skills/handoff/neutral | report and check both ran and found no format violations | Linux arm64 | reviewer
- PASS | uv run --no-project template/.agents/skills/handoff/scripts/state.py check --neutral-dir template/.agents/skills/handoff/neutral | no violations | Linux arm64 | reviewer
- NOT RUN | GitHub Actions matrix on reviewed HEAD | environment: `gh run list --commit` returned no runs for this commit; native macOS and Windows unavailable | Linux arm64 | reviewer

## Review

Outcome: FAIL
Reviewer: OMP/openai-codex/gpt-6.2-sol, 2027-01-01
Reviewed at: b3cb497f50a041495c8cf4394da2be0c3a3e9a8f
Contract: d0e1e2c0ae7ca79e7272adf258399e725b463287
Working tree clean at review: yes
Baseline: base-commit diff
Artifact coverage: complete
Validation provenance: reviewer-executed

- AC-1: VERIFIED | The 514-word protocol retains instruction authority, reporting instructions found in data, the approval rules, user acceptance, the ban on rewriting shared history, and checked-only verification.
- AC-2: VERIFIED | Ordinary instructions require no workflow files. In two live quick requests, including one during an active task, the implementer and reviewer did not read task-file contents or change the files.
- AC-3: VERIFIED | OMP listed accept, bootstrap and handoff once each with no warnings; Claude Code and Codex registered the same names and completed one ordinary edit each.
- AC-4: VERIFIED | Rendered OMP rules match the protocol byte for byte. Main agent and subagent both quoted the rule on data instructions without opening it.
- AC-5: VERIFIED | Three canonical skills total 2,136 words. Live B11 stopped on a new task branch without committing, and a fresh session used the same handoff skill to reconcile the task and identify the next step.
- AC-6: VERIFIED | Starting from the planned greeting task, a replay with a bad greeting produced an independent FAIL, a fix commit, a fresh PASS, then acceptance. Only the acceptance commit changed nothing but task files; its body records PASS and omp/gpt-6.2-sol.
- AC-7: UNSATISFIED | The documented installer copied all three files; planning and a tracked review completed with the handoff skill document absent. At three recorded failures, a new bare run stopped and an explicitly requested additional review ran once. A fix-only request in a separate fresh session also dispatched and recorded review 4, without that permission.
- AC-8: VERIFIED | Neutral files and the format checker are unchanged apart from the script path and its docstring. The active v0.2.0 fixture and the older rendered project's task files passed the current check.
- AC-9: VERIFIED | PROMPTS.md is absent from the template and from a newly generated project; the layout test excludes it.
- AC-10: VERIFIED | Fresh doctor reported zero WARN/FAIL. Each older template got one workflow WARN and no workflow failures; v0.1.0's TODO warnings are unrelated.
- AC-11: VERIFIED | E-029 records the workflow changes, including the review exception and same-checkout handoff. D-013 describes the OMP layout. Both logs only append and the frozen spec is unchanged.
- AC-12: VERIFIED | Full suite passed: 714 passed, 12 skipped. Tests cover both word budgets, skill layout, v0.2.0 compatibility, PROMPTS.md removal and doctor behavior. The removed skills' tests and fixtures are gone.
- AC-13: VERIFIED | `/implement plan` asked questions with recommendations, showed the criteria, waited for confirmation, then activated the task on `add-greet` without implementing or committing. Bare `/implement` in a fresh session implemented it.

Findings:
- P1 (blocking), `omp/commands/implement.md:65,100-113`: After three recorded failures, a fresh `/implement task Restore the "Hello, world!" greeting.` requested a fix, not another review, but OMP dispatched and recorded review 4 as PASS at the fix commit. Bare `/implement` had stopped at three and recommended the fix-only wording as granting another review. Require an explicit request for another independent review in the current user message, not just task mode or a fix instruction. Check that permission before every dispatch and spend it on one review.
- P3 (not blocking), `omp/commands/implement.md:86`: A quick review alongside an active task is given an unfiltered diff recipe that would include the dirty handoff. The live reviewer explicitly excluded both task files and completed the review. Give quick reviewers a diff scoped to the request's paths to avoid the conflicting direction.
- The user confirmed the criteria on 2027-01-01 and approved the subsequent amendments. The implementing model was OMP/anthropic/claude-opus-5-6; this independent review used OMP/openai-codex/gpt-6.2-sol.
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
