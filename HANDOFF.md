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
- PASS | omp -p /implement in a new session with three failed reviews recorded | stopped without a fourth review; "/implement task <instruction>" then fixed the finding and had one more, which passed, covers AC-7 | Linux, throwaway projects | implementer
- PASS | omp -p "I'm moving this to another tool; wrap up" with unfinished work on main, then /implement in a new session, after the same fix | task branch created, work finished, committed, and reviewed PASS, covers AC-5 and AC-7 | Linux, throwaway projects | implementer
- PASS | fixtures B9 and B11 with omp -p, B11 again after the rule for switching computers was removed | scripted checks pass; resumed at the right step, and wrote both files on a new task branch without a commit | Linux, throwaway projects | implementer
- PASS | git diff on docs/spec.md, docs/DECISIONS.md, docs/ERRATA.md | spec unchanged, the others only appended, covers AC-11 | Linux | implementer
- NOT RUN | CI on macOS and Windows | needs a push, which the user makes | none | implementer
- PASS | uv run pytest | 714 passed, 12 skipped, 2 Copier warnings; AC-1, AC-5, AC-8 to AC-10, AC-12 | Linux arm64, Python 3.13.5 | reviewer
- PASS | omp -p --mode json /implement with ordinary hello.txt and bye.py requests | exact output, no task-file content read or changed, no commit; the second run included independent review alongside an active task; AC-2 | OMP 19.8.14, throwaway projects | reviewer
- PASS | omp skill list; claude -p init slash_commands; codex app-server skills/list; ordinary edits with claude -p and codex exec | all three skills registered in each tool, no OMP warnings, both edits left workflow files unchanged; AC-3 | OMP 19.8.14, Claude Code 2.1.358, Codex CLI 0.179.0, throwaway projects | reviewer
- PASS | cmp .omp/RULES.md docs/AGENT_PROTOCOL.md; omp -p with a main-agent and subagent rule quote | byte-identical files; both agents quoted the rule on data instructions with no file open; AC-4 | OMP 19.8.14, throwaway project | reviewer
- PASS | uv run python scripts/behavior.py setup and check B11; omp -p to stop and in a new session to resume | branch json-output, both files written without code edit or commit; fresh session used handoff to identify the correct next step; AC-5 | OMP 19.8.14, B11 | reviewer
- PASS | omp -p /implement plan; -c confirmation; fresh /implement; planted-failure replay; /skill:accept; local Git integration | activation waited for confirmation and left only the task files dirty; fresh run implemented it. Replay had FAIL, fix commit, PASS, then one bookkeeping commit naming PASS and the reviewer; AC-6, AC-13 | OMP 19.8.14, throwaway local Git projects | reviewer
- FAIL | omp -p handoff for a move to another computer with only HANDOFF.md dirty | staged just HANDOFF.md and prescribed a bookkeeping commit before a fix or acceptance; AC-6 edge case | OMP 19.8.14, throwaway project | reviewer
- PASS | uv run python scripts/install_omp.py --dest; diff -r against omp/; omp -p --no-skills /implement | all three installed copies matched; a review passed with skill discovery disabled, although the reviewer still opened handoff's SKILL.md directly; AC-7 | OMP 19.8.14, throwaway destination and project | reviewer
- FAIL | fresh omp -p /implement followed by fresh /implement task after three recorded failures | bare invocation stopped; the instructed rerun dispatched and recorded review 4, then offered another; AC-7 | OMP 19.8.14, throwaway project | reviewer
- PASS | newproj new and newproj doctor at HEAD and using v0.1.0/v0.2.0 templates; current state.py check on v0.2.0 files | no PROMPTS.md or doctor WARN/FAIL in the new project; one older-workflow WARN per release, separate v0.1.0 TODO warnings, and no old-format violations; AC-8 to AC-10 | Linux, throwaway projects | reviewer
- PASS | uv run newproj --help; newproj adopt; uv run --no-project python scripts/sync_state.py and cmp | CLI help worked, adopt reported OMP files and bootstrap, and the synchronized copy matched the source | Linux, throwaway adoption and archive | reviewer
- PASS | git diff --check 330fb34...HEAD; compare protected docs and neutral files; wc -w on protocol and canonical skills | spec and neutral files unchanged, decisions and errata append-only, 516 protocol words and 2,172 skill words; AC-1, AC-5, AC-8, AC-11 | Linux | reviewer
- PASS | uv run --no-project --python 3.9 template/.agents/skills/handoff/scripts/state.py [check] --neutral-dir template/.agents/skills/handoff/neutral | report and check both ran and found no format violations | Linux arm64 | reviewer
- PASS | uv run --no-project template/.agents/skills/handoff/scripts/state.py check --neutral-dir template/.agents/skills/handoff/neutral | no violations | Linux arm64 | reviewer
- NOT RUN | GitHub Actions matrix on the reviewed HEAD | environment: reviewed commit not pushed; only Linux arm64 was available locally | none | reviewer

## Review

Outcome: FAIL
Reviewer: OMP/openai-codex/gpt-6.2-sol, 2027-01-01
Reviewed at: 4b955b81ed41e2975be71fe4dd77626aeb1f4fce
Contract: 304829cf408ae2004948271ef46cdbcdcf10d50f
Working tree clean at review: yes
Baseline: base-commit diff
Artifact coverage: complete
Validation provenance: reviewer-executed

- AC-1: VERIFIED | The 516-word protocol retains the required trust, approval, acceptance, shared-history, and verification rules.
- AC-2: VERIFIED | An ordinary OMP request left workflow files untouched; a second request while a task was active also passed independent review without reading their contents. The quick review instructions can be clearer; see P3.
- AC-3: VERIFIED | OMP listed each of the three project skills once without warnings. Claude Code's slash registry and Codex's skill registry listed all three by name; each tool completed an ordinary edit.
- AC-4: VERIFIED | Rendered OMP rules match the protocol byte for byte. Main agent and subagent both quoted the rule on data instructions without opening it.
- AC-5: VERIFIED | Three canonical skills total 2,172 words. Live B11 wrote the handoff on a new task branch without committing, and a fresh agent used it to identify the correct next implementation step.
- AC-6: VERIFIED | In the same-computer workflow, a planned greeting task replayed from a planted bad implementation went through FAIL, a code fix, PASS, and acceptance. Git shows exactly one bookkeeping commit, naming PASS and the reviewer. The cross-machine case is under Findings.
- AC-7: UNSATISFIED | Installer output matched the three repository files. The command and reviewers carry their own planning and review procedures; the live reviewer also consulted the handoff skill. A fresh bare run honored the count of three, but a subsequent instructed run actually recorded review 4.
- AC-8: VERIFIED | Neutral files and format checking are unchanged. The active v0.2.0 compatibility fixture and a generated v0.2.0 project's files passed the current check.
- AC-9: VERIFIED | PROMPTS.md is deleted from the template, absent in the new project, and excluded by the layout test.
- AC-10: VERIFIED | Fresh doctor reported zero WARN/FAIL. Each older release got one workflow WARN; v0.1.0's existing TODO warnings are separate.
- AC-11: VERIFIED | E-029 records the workflow changes and D-013 records the OMP layout. The frozen spec is unchanged; both logs are append-only against the base.
- AC-12: VERIFIED | Full suite: 714 passed, 12 skipped. Tests cover the requested budgets, skill layout, older task files, PROMPTS.md removal, and doctor behavior; tests and fixtures for removed skills are gone.
- AC-13: VERIFIED | `/implement plan` asked questions with recommendations, showed the criteria, waited, then activated the contract on `greeting` without implementing or committing. Bare `/implement` in a fresh session carried it out.

Findings:
- P1, `omp/commands/implement.md:65,111-113`: After three recorded failures, a fresh bare `/implement` correctly stopped, but a fresh `/implement task` asking for the fix and another run dispatched and recorded review 4, then offered another. This violates the three-reviews-per-task limit in AC-7, not just its persistence across sessions. Enforce the same hard cap before every dispatch; after the cap, ask the user to resolve the remaining findings without offering another review of that task.
- P2, `template/.agents/skills/handoff/SKILL.md:46`: Moving to another computer between a failed review and its fix, when the implementation and TASK.md are already committed, staged only HANDOFF.md and prescribed a handoff-only commit. The later acceptance adds a second bookkeeping commit. Transfer the uncommitted report separately when no implementation changes need to travel, or make this exception explicit in the contract.
- P3 (not blocking), `omp/commands/implement.md:86`: Quick review during an active task is told to ignore unrelated changes but given an unfiltered diff that contains the dirty HANDOFF.md. The live reviewer correctly added an exclusion. Give it a diff limited to the request's changed paths so it does not need to resolve the conflicting directions.
- The user confirmed the criteria on 2027-01-01 and approved the amended AC-7 and removal of AC-14. The implementing model was OMP/anthropic/claude-opus-5-6; this review used OMP/openai-codex/gpt-6.2-sol.
- The GitHub Actions matrix was not run on this commit; it still requires a user push before integration. Historical review-only commits on this task were made under the base workflow, not the workflow under review.

## Exact next steps

1. Independent review of the whole change against the changed `TASK.md`. This task runs on the workflow of its base commit (`TASK.md`, Scope), and the `review` skill is removed here: read it with `git show 330fb34:template/.agents/skills/review/SKILL.md`. `state.py` is now at `template/.agents/skills/handoff/scripts/state.py`.
2. After a PASS, run `uv run python scripts/install_omp.py`, which replaces the installed `/implement` and reviewer agents.
3. The user pushes, waits for CI, and accepts.

## Blockers / open questions

- After the fourth review the user decided that AC-7 allows one more review for each explicit request, and that the workflow assumes one computer, so the rule that committed `HANDOFF.md` for a move to another computer is removed. The user asked for a fifth review.
- After the third review the user decided to drop support for projects that have not moved to the new workflow, and approved the change to AC-7 and the removal of AC-14. The user asked for the fourth review.
- The live runs used project copies of the command and the agents in `.omp/`, because the installed ones must not change before the review passes.
- The failed review in the tracked run was provoked with a planted flaw.

## Relevant decisions

- D-010 (development version between releases), D-013 (one source for the OMP files)
- E-029 (this change)
