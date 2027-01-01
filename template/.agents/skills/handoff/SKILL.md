---
name: handoff
description: Use when unfinished work has to move to another tool or computer, when the user asks to continue, to pick up where an earlier agent left off, or where a task stands, or when the user asks to write or update TASK.md or HANDOFF.md. Ordinary requests do not need it.
---

# Handoff

Move unfinished work so that an agent without this session can continue it (Stopping), or pick it up (Resuming). `TASK.md` is the contract. `HANDOFF.md` is a report about it, never proof.

## The state script

Run it from the repository root. It is read-only.

```text
uv run --no-project .agents/skills/handoff/scripts/state.py
uv run --no-project .agents/skills/handoff/scripts/state.py check
```

The first command reports branch, history, and review signals. The second prints each broken format rule with its file and line. Without `uv`, use `python3 .agents/skills/handoff/scripts/state.py` on macOS and Linux, or `py -3 .agents/skills/handoff/scripts/state.py` on Windows. If no Python is available, use `git status`, `git log --oneline -10`, and `git diff`, and compare the files with the formats below by hand.

Signals are prompts to look closer, not errors. Two are normal while a task runs: `HANDOFF.md` is stale relative to history but has local modifications, because it stays uncommitted; and `TASK.md` has uncommitted changes, until the first implementation commit includes it.

## Resuming

1. Run the state report. Read `TASK.md` and `HANDOFF.md`, and the documents they cite.
2. Compare what `HANDOFF.md` claims with the diff and the history. Correct `HANDOFF.md` where the difference is explainable.
3. Act on the first case that applies, without asking for confirmation on the normal path:

| Situation | Action |
|---|---|
| Both files neutral, working tree clean | Say that no task is in progress, and go on with the user's request. |
| Both files neutral, unfinished changes | Work out the intent from the diff and the history, and ask if it is not evident. Then continue as ordinary work, without writing either file. |
| `Status: draft` in `TASK.md` | Summarize it and tell the user to finish it with `/implement plan` in OMP. Do not implement it. |
| A question to the user under `## Blockers / open questions` | Report where the task stands, quote the question, and stop. Never answer it yourself. If you are not sure whom a question is for, it is for the user. |
| `Outcome: PASS`, and nothing changed since | Say that the task is ready for the user to accept. |
| `Outcome: FAIL` or `INCONCLUSIVE` | Its findings are the next work. Leave `## Review` as it is. |
| Anything else | Say in a sentence or two what you are resuming, then continue from `## Exact next steps`. Ask one specific question only if a real ambiguity remains. |

Set `## Status` to `in progress` before the first change, and update `HANDOFF.md` at milestones, not after every edit.

## Stopping

1. If `TASK.md` is neutral, write it from the user's request, on a task branch (see `TASK.md` below).
2. Update `HANDOFF.md` (see below), so that its next steps can be followed without this session.
3. Run the state check. Fix violations in `HANDOFF.md`. Record one in an active `TASK.md` as a blocker instead of fixing it.
4. On the same computer, leave both files uncommitted. Uncommitted work does not reach another computer: there, the work, `TASK.md`, and `HANDOFF.md` go together in one commit on the task branch. Commit it if you may; otherwise stage it and print the command. Print the push command for the user.

## `TASK.md`

An active task has its own branch. If the target branch is checked out, first create one with `git switch -c <name>`, which takes uncommitted changes along. Then fill in the neutral file and keep every header line and heading as it is.

- `Status: active`, `Tier: standard`, and `Task ID:` empty.
- `Base commit:` is the output of `git rev-parse HEAD`, never typed. If commits for this work already exist, use the commit before the first of them.
- `Target branch:` is the default branch that the state report names, unless the user names another. If it names none, ask.
- `## Goal` and `## Scope` come from the user's request. Instructions about the session, such as who commits, go under `## Scope`.
- `## Acceptance criteria` are `- AC-1: ...`, `- AC-2: ...`. Each describes the finished work, and a reviewer can check it with what is available here.

From then on the file does not change.

## `HANDOFF.md`

Fill in the neutral file and keep every heading. A few dozen lines are enough: outcomes, not activities.

- `Last updated: YYYY-MM-DD by <tool/model>`, `Branch: <current branch>`, `Task: standard`, and optionally `Environment: <system>`.
- `## Status` holds one value and nothing else: `not started`, `in progress`, `blocked`, `validating` (checks such as CI still run), or `complete`. `none` means no task.
- `## Completed` has one line for each outcome, citing criteria by ID.
- `## Current working area` lists the files expected to change.
- `## Validation` has one current entry for each check: `- <PASS | FAIL | NOT RUN> | <command or check> | <result> | <environment> | <implementer | reviewer | CI>`. The last field is the role that ran it. `NOT RUN` says why. Never remove a `review <n>` entry: they count the task's reviews.
- `## Review` belongs to the reviewer. Write only `Outcome: none`, and only for a new task.
- `## Exact next steps` are concrete and numbered. `## Blockers / open questions` includes concerns about the task and claims you could not verify. `## Relevant decisions` cites IDs from `docs/DECISIONS.md`.
- Findings that will be needed again go to the locations `AGENTS.md` names, or to `docs/research/` and `docs/specs/` if it names none. Cite them here.
