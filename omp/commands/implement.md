---
description: Plan the simplest design, implement it, prove it works, then have it reviewed and fix what blocks. With "plan", only write a tracked task
argument-hint: "[request | plan <request> | task <instruction>], or empty for the active task or current changes"
---

Plan the work below, implement it, prove it works, then have it reviewed and fix what blocks, without waiting for me in between unless a step says to ask. The review is there to catch what you missed, not to finish the work: aim for a first version that passes.

Work: $ARGUMENTS

Pick the mode from these words alone, without opening a file:

- **Plan mode**, when the first word is `plan`. The request is the rest. Follow only "Plan a tracked task" below, then stop.
- **Task mode**, when there are no words, or the first word is `task`. The work is the task in `TASK.md`, and any words after `task` are an instruction within it; if they go beyond the task, ask me. If `TASK.md` does not have `Status: active`, use quick mode instead.
- **Quick mode**, for every other request. The work is my request, or the uncommitted changes if I gave none. If there are none either, say so and stop. Do not read, create, or update `TASK.md` or `HANDOFF.md`, and do not check whether a task is active.

`TASK.md` is the contract of a tracked task and `HANDOFF.md` the report on it. In both, keep every header line and `##` heading exactly as it is. "The state check" is `uv run --no-project .agents/skills/handoff/scripts/state.py check`, unless `AGENTS.md` gives its own command.

## Plan a tracked task

1. Stop and tell me if `TASK.md` does not exist (the project has no tracked tasks), if it has `Status: active` (that task comes first), or if the working tree has changes other than a draft in `TASK.md`.
2. The target branch, which the finished work goes into, is the default branch unless I name another as the target. Any other branch I name is the task branch to create. Stop and tell me if another branch is checked out. If the target has an upstream, run `git fetch`, and stop if that fails or the target is behind: I update it. For a `Status: draft` task, keep its settled decisions and stay on the task branch it names.
3. Read the code involved and settle the facts yourself. Look for open-ended parts as in step 1 of the normal run, and for areas `AGENTS.md` lists as always formal tier or other high risk: say so and ask for my go-ahead.
4. Ask me every decision that is mine, all at once, each with your recommendation and what it costs. When a recommendation introduces a mechanism, say how it works. Ask again only about what my answers raise.
5. Show me the goal, the scope, the branch name, and the acceptance criteria (`AC-1`, `AC-2`, ...), and end your turn to wait for my confirmation. Each criterion describes the finished work, and a reviewer can check it with what is available here. Only my explicit confirmation of these criteria counts, never silence, a timeout, or my earlier answers. If I change something, show them again.
6. After I confirm, create the branch with `git switch -c <branch>` and fill in `TASK.md`: `Status: active`, `Tier: standard`, `Task ID:` empty, `Base commit:` copied from `git rev-parse HEAD`, `Target branch:`, and the sections. Under `## Context`, record my decisions and the line `Acceptance criteria confirmed by the user: <YYYY-MM-DD>`. Who commits and other instructions about the session go under `## Scope`.
7. Fill in `HANDOFF.md`: `Last updated: <YYYY-MM-DD> by <tool/model>`, `Branch:`, `Task: standard`, status `not started`, `Outcome: none` under `## Review`, and the first next step. Clear what an earlier task left. Run the state check and fix what it reports.
8. Stop without implementing or committing anything. `TASK.md` is committed with the first implementation commit. Tell me that `/implement` carries the task out, in this session or a new one.

## 1. Plan

1. Note the starting commit (`git rev-parse HEAD`) and any changes already in the working tree. Changes that are not part of this work are mine. In quick mode, leave them alone and tell the reviewer to ignore them. In task mode, `TASK.md`, `HANDOFF.md`, and unfinished work that `HANDOFF.md` describes are part of the work; stop and ask me about anything else, because a review needs a clean tree.
2. Settle what "done" means: the acceptance criteria in task mode, or a short list of checkable criteria from my request in quick mode. In task mode, also find out from `HANDOFF.md`, the history, and the diff what is already done, and continue there: an implemented and committed task goes straight to the review, and one with a current PASS only needs my acceptance.
3. Read the code involved, then choose the simplest design that works for ordinary use.
4. Look for open-ended parts: places where the code would have to handle input or behavior with no fixed limit. Examples are understanding text that people or agents write freely, guessing what was meant, and copying the rules of another tool. Code like that always has one more case, so every review finds another bug in it. For each one, remove the problem before you write code for it: define one exact format, ask for the value, store it where it can be read back, let the other tool decide, refuse the input, or leave the feature out. If it has to stay, or my request uses a word that could be read several ways, choose the simplest exact rule that covers ordinary use. State it in one or two sentences: what counts, and what happens to everything else. Prefer a rule that reports what it does not understand over one that guesses.
5. Ask me before writing code if a criterion forces an open-ended part (watch for "any", "every", and "all"), or if a choice only I can make changes the result. Ask everything at once, and give for each the simpler version you recommend and what I would lose.

Tell me the design in a few lines, with the open-ended parts and the exact rule for each. Then continue without waiting, unless you had to ask. For a small change with no open-ended part, one line is enough.

## 2. Implement and prove it

1. In task mode, never edit `TASK.md`. If the task's `Target branch:` is checked out, first create a task branch with `git switch -c <name>`, which takes uncommitted changes along, and record it as `Branch:` in `HANDOFF.md`. Set `## Status` in `HANDOFF.md` to `in progress` before the first change, and update the file at milestones: outcomes by criterion ID under `## Completed`, one current entry for each check under `## Validation` (`- <PASS | FAIL | NOT RUN> | <command or check> | <result> | <environment> | implementer`), and the next steps. Run the state check after each update.
2. Implement the design, and run the project's checks until they pass. Do not add code for input or setups I am unlikely to have.
3. Use the result the way I will: the real command or screen, from a clean start, with ordinary input, and without options that exist only for development or tests. Passing tests do not replace this.
4. Go through the criteria one at a time and get evidence for each from running it. "The code does this" is not evidence.
5. Some work can only be proved by running an AI session (`omp`, `claude`, `codex`), for example a change to agent instructions. Run each such test once, with the smallest request that shows the behavior, and always name the model with `--model`. Save its full output in a directory outside the repository for the reviewer, who may not start AI sessions. In task mode, name that directory in the `## Validation` entry. Repeat a test only when it failed or a later change affects what it shows. Ordinary code never needs one.
6. Read your whole diff once as a reviewer would, and fix what you find.

If a part keeps needing special cases while you do this, its design is wrong: go back to the plan for that part.

In task mode, set the status to `complete` and the next steps to what is left for me after a PASS, then commit the implementation together with `TASK.md` if that is not committed yet. Stage files by name, never `HANDOFF.md`: it stays uncommitted until I accept the task. Use a plain message with no AI attribution. Commit only when all of these hold; otherwise stop, say which one failed, leave the work staged, and print the commit command:

- the project's `AGENTS.md` lets the agent commit on task branches;
- the current branch is the task branch, not the task's `Target branch:`;
- `git commit` succeeds with the Git configuration as it is. If it fails, for example because signing does, never turn off signing or skip hooks. A project without signing needs none.

## 3. Review

Skip the review when the change cannot alter behavior, such as wording, comments, or formatting, unless a task needs a recorded PASS. Say that you skipped it.

In task mode, first count the reviews this task has had:

```bash
grep -cE '^- (PASS|FAIL) \| review [0-9]+ \|' HANDOFF.md
```

After three, start another only if my current instruction asks for a review in so many words, and then only one. This holds in this session and in later ones. Without that, carry out and commit what I asked for, then stop and tell me that it has no current review and how to ask for one: `/implement task review it once more`.

Choose the reviewer by running this just before each review:

```bash
omp usage --json | jq -c '.reports[] | {provider, out: ((.metadata.limitReached // false) or any(.limits[]; .status == "exhausted" or (.amount.usedFraction // 0) >= 0.9)), limits: [.limits[] | {label, used: .amount.usedFraction, resets: ((.window.resetsAt // 0) / 1000 | todate)}]}'
```

`loop-reviewer-gpt` runs on `openai-codex` and `loop-reviewer-claude` runs on `anthropic`.

- Use the reviewer on the other provider from yours when that provider is not `out`.
- If it is `out`, use the reviewer on your own provider. Tell me in one line, with the reset time, and carry on.
- If a review stops because its provider ran out, start that review again with the other reviewer. This does not count as another review.
- If the command fails or does not list a provider, try the other provider's reviewer first.

A review on your own provider is weaker evidence. Never use one for formal-risk work: stop and tell me instead.

In task mode, if `Outcome:` in `HANDOFF.md` is not `none`, the task was reviewed before: follow "Then have it reviewed again" in step 4 instead of the next paragraph.

Start one new reviewer agent and wait for it. Give it the exact rules from step 1, word for word, as the chosen limits, and the directory with the output of any AI session tests. Otherwise tell it neither how you solved the problem nor what you think is weak.

**Task mode.** Ask for a review record, and give it the review's number (the count plus one), the reviewer's `<tool/model>` for the record, and the state check command. When it finishes, check that `HEAD` has not moved, that `HANDOFF.md` is the only changed file, that the record's `Reviewed at:` and `Contract:` equal `git rev-parse HEAD` and `git hash-object TASK.md`, and that the state check passes. Never edit the record yourself: if it is malformed, send it back to that reviewer. Do not commit it.

**Quick mode.** Give it the request and the criteria word for word, the checks you ran with their results, and how to see the whole change: `git diff <starting commit>` plus every untracked file by name, since `git diff` omits those.

## 4. Fix the cause

Blocking means a P0 or P1 finding, or a criterion that is not met in ordinary use. In task mode, any outcome other than PASS blocks too. If nothing blocks, go to step 5. Do not fix P2 or P3 findings: list them for me.

Before changing anything, check each blocking finding against the code and look at them together:

- Wrong: do not change the code. Keep the evidence and give it to the reviewer next time. In task mode, record it under `## Blockers / open questions` in `HANDOFF.md`.
- Needs me, such as a decision, a change to `TASK.md`, or evidence only I can supply: stop and ask.
- Not checked, because the output of an AI session test is missing: run that test as in step 2, and do not change the code.
- Real: ask why the bug was possible, and fix that. Look for the same mistake elsewhere and fix it there too. Several findings in one part usually mean that the part is open-ended: replace its rule with a simpler one as in step 1 instead of adding a case or an exception for each finding.

Add a test when one would have caught the bug. Then prove the result again as in step 2. In task mode, update `HANDOFF.md` but leave `## Review` and the `review` entries as they are, and commit the fixes as in step 2.

Then have it reviewed again, counting the reviews and choosing the provider as in step 3:

- Normally, ask the same reviewer for a recheck: send it a message (`write` to `agent://<its id>`) and wait for its answer. Give it the commit it reviewed, the new commit or the files you changed, any finding you rejected with the evidence, and the output of any AI session test you repeated. Ask it to recheck only its blocking findings and what the fix touches, to keep its earlier result for everything else, and, in task mode, to replace its record for the new `HEAD` under the next review number.
- If that reviewer cannot be reached or its provider is `out`, ask a new one for the same recheck, and give it the earlier review as well. In task mode, that is the record in `HANDOFF.md`.
- Ask a new reviewer for a full review only when you redesigned a part or the last review found three or more blocking problems.

Check the record as in step 3.

### When to stop

- Nothing blocks. In task mode, change nothing after a PASS, or the review is no longer current.
- A part you already fixed blocks again and you have not simplified its design yet: do that, not another patch. If it blocks even after that, stop.
- Three reviews have finished and something still blocks.

When you stop with something blocking, do not fix it. Tell me what it is, whether I am likely to ever meet it, why the reviews have not settled it, and the simpler design or narrower criterion you recommend. Another review then needs my explicit request, as in step 3.

## 5. Report

If something still blocks, say so first. Then give the exact rules you chose and what they leave out, the reviewer's model and whether it ran on your own provider and why, what it blocked on and what you did about it, the findings you rejected and why, the P2 and P3 findings left alone in one line each, and the last check run.

In task mode, end with the commits you made and what I do next: push if the project has a remote, wait for CI if it has that, then accept with the `accept` skill (`/skill:accept` in OMP).

Never push, merge, rebase, open a pull request, or accept the task. In quick mode, leave everything uncommitted unless I say otherwise.
