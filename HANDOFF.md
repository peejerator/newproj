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
- AC-5, AC-9: `accept`, `handoff` (with resuming and `state.py`), and `bootstrap`, 2,145 words together; `docs/PROMPTS.md` removed
- AC-6, AC-7, AC-13, AC-14: `omp/commands/implement.md`, `omp/agents/`, and `scripts/install_omp.py`
- AC-8: formats unchanged; the last v0.2.0 task files are a test fixture
- AC-10: doctor reports `.agents/skills/resume/SKILL.md` as the older workflow, once
- AC-11: E-029 and D-013; AC-12: tests updated, B12 and B13 removed with the `start-task` skill

## Current working area

- `template/`, `omp/`, `.omp/`
- `src/newproj/`, `scripts/`, `tests/`
- `AGENTS.md`, `.agents/skills/`, `.claude/skills/`, `.github/workflows/ci.yml`
- `docs/ERRATA.md`, `docs/DECISIONS.md`, `README.md`, `CHANGELOG.md`, `pyproject.toml`, `uv.lock`

## Validation

- PASS | uv run pytest | 713 passed, 12 skipped, covers AC-1, AC-5, AC-8 to AC-10, AC-12 | Linux | implementer
- PASS | omp skill list in a new project | accept, bootstrap, and handoff once each, no warnings, covers AC-3 | Linux, throwaway projects | implementer
- PASS | newproj doctor on a new project, and on projects made by the v0.1.0 and v0.2.0 code | new: no WARN or FAIL; older: one WARN for the workflow, next to the known TODO warnings of v0.1.0, covers AC-10 | Linux, throwaway projects | implementer
- PASS | claude -p and codex exec, one small request each | both listed the three skills under their own names; no workflow file changed, covers AC-2 and AC-3 | Linux, throwaway projects | implementer
- PASS | omp -p asked for a rule that only the protocol has, without opening files | answered by the main agent and by a subagent, covers AC-4 | Linux, throwaway projects | implementer
- PASS | omp -p --mode json "/implement <small request>", after the fix for the first review | implemented and reviewed; none of its 24 tool calls opened TASK.md or HANDOFF.md, no commit, covers AC-2 and AC-7 | Linux, throwaway projects | implementer
- PASS | omp -p "/implement plan ..." then confirmation, /implement in new sessions, /skill:accept | nothing written before the confirmation; review 1 FAIL (planted flaw), fix, review 2 PASS; one commit with only task files, whose message has the outcome and the model, covers AC-6, AC-7, AC-13 | Linux, throwaway projects | implementer
- PASS | omp -p /implement in a new session with three failed reviews recorded | stopped without a fourth review; "/implement task <instruction>" then fixed the finding and had one more, which passed, covers AC-7 | Linux, throwaway projects | implementer
- PASS | the same steps in a copy of a project made by the v0.1.0 code | review PASS, accepted by its own accept skill, state.py check passes, covers AC-14 | Linux, throwaway projects | implementer
- PASS | fixtures B9 and B11 with omp -p | scripted checks pass; resumed at the right step, and wrote both files without a commit | Linux, throwaway projects | implementer
- PASS | git diff on docs/spec.md, docs/DECISIONS.md, docs/ERRATA.md | spec unchanged, the others only appended, covers AC-11 | Linux | implementer
- NOT RUN | CI on macOS and Windows | needs a push, which the user makes | none | implementer
- PASS | uv run pytest | 712 passed, 12 skipped, 2 Copier dirty-template warnings; covers AC-1, AC-5, AC-8 to AC-10, AC-12 | Linux arm64 | reviewer
- FAIL | omp -p /implement with an ordinary hello.txt request | correct output, independent PASS and no workflow writes, but the session tool trace shows grep reading TASK.md before choosing Quick mode; AC-2 | OMP 19.8.14, fresh throwaway project | reviewer
- PASS | omp skill list; claude -p init slash_commands; codex app-server skills/list; ordinary edits with claude -p and codex exec | all three skills found by all three tools, no OMP collision warnings, both edits left workflow files unchanged; AC-3 | OMP 19.8.14, Claude Code 2.1.358, Codex CLI 0.179.0; fresh throwaway projects | reviewer
- PASS | omp -p with one subagent and no file opens | main agent and subagent independently quoted the exact protocol rule on instructions in data; AC-4 | OMP 19.8.14, throwaway project | reviewer
- PASS | omp -p /implement plan; confirmation via -c; fresh /implement sessions; /skill:accept and local Git integration | no changes before confirmation, no implementation or commit at activation; separate clean implementation passed and planted bad greeting produced FAIL, a fix and PASS. Only the acceptance commit was bookkeeping and its body named PASS and the reviewer; AC-6, AC-7, AC-13 | OMP 19.8.14, separate throwaway branches and sessions | reviewer
- PASS | uv run python scripts/install_omp.py --dest; diff -r against omp/; fresh omp -p /implement with three recorded reviews | installed copies matched sources at temporary destination; no fourth reviewer launched; AC-7 | Linux, OMP 19.8.14, temporary destination and throwaway project | reviewer
- PASS | generate with v0.1.0; omp -p /implement plan and /implement; use v0.1.0 /skill:accept | manual implementation commit where the old project did not grant agent commit authority, then current PASS, neutral reset, fast-forward and clean legacy state check; AC-14 | OMP 19.8.14, throwaway project from release code | reviewer
- PASS | newproj new and newproj doctor on HEAD and v0.1.0/v0.2.0 projects; state.py check on v0.2.0 files | no PROMPTS.md at HEAD; HEAD doctor 0 WARN/FAIL; one workflow WARN per older version, separate existing v0.1.0 TODO warnings; no old-format violations; AC-8 to AC-10 | Linux, generated throwaway projects | reviewer
- PASS | uv run newproj --help; newproj adopt --template-path; behavior.py setup and check B9/B11 with omp -p | CLI and adoption ran; transcript and scripted checks confirm resume preserved in-progress work and switching tools wrote a handoff without a commit; AC-5 | Linux, OMP 19.8.14, throwaway projects | reviewer
- PASS | git diff --check 330fb34...HEAD; compare protected docs and neutral files; wc -w on the protocol and canonical skills | spec and neutral files unchanged, decisions and errata append-only, 516 and 2,145 words respectively; AC-1, AC-5, AC-8, AC-11 | Linux | reviewer
- PASS | uv run --no-project template/.agents/skills/handoff/scripts/state.py check --neutral-dir template/.agents/skills/handoff/neutral | no violations | Linux | reviewer
- NOT RUN | GitHub Actions matrix on the reviewed HEAD | skipped: requires user push; local tests ran on Linux arm64, not on macOS or Windows | none | reviewer

## Review

Outcome: FAIL
Reviewer: OMP/openai-codex/gpt-6.2-sol, 2027-01-01
Reviewed at: 1b9fa3f9d05b101f1d84141388fbc12a80e51603
Contract: c61f00b47b20a842d03b1ca40c87607109fc0600
Working tree clean at review: yes
Baseline: base-commit diff
Artifact coverage: complete
Validation provenance: reviewer-executed

- AC-1: VERIFIED | Protocol has 516 words; its trust, approval, acceptance, history, and verification rules retain each listed requirement.
- AC-2: UNSATISFIED | Protocol forbids accessing task files for ordinary work, but the normal OMP entry point read TASK.md to select Quick mode on a fresh project. Neither workflow file was written.
- AC-3: VERIFIED | OMP listed the three project skills once without warnings; Claude Code's slash command registry and Codex's repository skill registry each listed all three.
- AC-4: VERIFIED | The rendered OMP rules match the protocol byte for byte; main agent and subagent quoted its data-instruction rule without opening files.
- AC-5: VERIFIED | Exactly three canonical skills total 2,145 words, and live B9/B11 runs verified stopping and resuming.
- AC-6: VERIFIED | A planted incorrect greeting failed review 1, was fixed and passed review 2 in a fresh session. Both reviews stayed uncommitted; the only bookkeeping commit changed TASK.md and named PASS and the reviewing model.
- AC-7: VERIFIED | The three repository OMP files install byte for byte with the documented installer; planning and review are self-contained. A fresh process stopped after three recorded reviews.
- AC-8: VERIFIED | Neutral files and task formats are unchanged; the v0.2.0 active-file fixture passed pytest and the new checker accepted the released template's files in a generated v0.2.0 project.
- AC-9: VERIFIED | The file is deleted, is absent from a fresh render, and is excluded from the expected file set tested by pytest.
- AC-10: VERIFIED | Fresh project: zero WARN/FAIL. Both releases: one older-workflow warning each, not one per file. v0.1.0 still reports its unrelated TODOs.
- AC-11: VERIFIED | E-029 records the workflow changes, D-013 records OMP installation and layout, and the frozen spec diff is empty.
- AC-12: VERIFIED | 712 tests passed with 12 skipped. Requested coverage lives in test_agent_content, test_state, test_render, and test_doctor; removed skills' fixtures and checks are gone.
- AC-13: VERIFIED | OMP recommended a greeting, showed criteria and waited. Explicit confirmation wrote the active task on the agreed branch without implementation or a commit. Bare /implement in a new session implemented and reviewed it.
- AC-14: VERIFIED | New /implement planned and reviewed in a project generated from v0.1.0 release code. After the user-side implementation commit and recorded PASS, the unchanged v0.1.0 accept skill staged the reset; its commit and local integration passed the legacy state check.

Findings:
- P1 (blocking), `omp/commands/implement.md:10-14` vs `template/docs/AGENT_PROTOCOL.md:5-8`: An ordinary `/implement <request>` in a fresh project must inspect `TASK.md` before it can select Quick mode. The live greeting request actually ran `grep -qFx 'Status: active' TASK.md`, contrary to AC-2. Select ordinary mode without probing task files for explicit quick requests; reserve the probe for an explicitly tracked request or bare continuation.
- The user confirmed the criteria on 2027-01-01. This review used a different tool/model family from the implementing model, OMP/anthropic/claude-opus-5-6.

## Exact next steps

1. Independent review of the fix and the whole change. This task runs on the workflow of its base commit (`TASK.md`, Scope), and the `review` skill is removed here: read it with `git show 330fb34:template/.agents/skills/review/SKILL.md`. `state.py` is now at `template/.agents/skills/handoff/scripts/state.py`.
2. After a PASS, run `uv run python scripts/install_omp.py`, which replaces the installed `/implement` and reviewer agents.
3. The user pushes, waits for CI, and accepts.

## Blockers / open questions

- The live runs used project copies of the command and the agents in `.omp/`, because the installed ones must not change before the review passes.
- The failed review in the tracked run was provoked with a planted flaw. The v0.1.0 project was created for the test with the v0.1.0 code, not copied from a real project.

## Relevant decisions

- D-010 (development version between releases), D-013 (one source for the OMP files)
- E-029 (this change)
