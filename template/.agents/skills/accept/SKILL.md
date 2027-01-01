---
name: accept
description: Use when the user accepts the current task, to verify a current PASS review, reset TASK.md and HANDOFF.md to the neutral state, and stage the acceptance commit on the task's branch.
disable-model-invocation: true
---

# Accept

Record the user's acceptance of the current task. Run this only on the user's explicit instruction. Never commit, push, or merge: stage the files and print the commands.

## Steps

1. Read `TASK.md` and `HANDOFF.md`. Note the goal, `Target branch:`, the current branch, and the `Outcome:` and `Reviewer:` lines under `## Review`; step 4 clears them.
2. Check that the review is a current PASS:
   - `## Review` has `Outcome: PASS`;
   - `git diff --name-only <Reviewed at> HEAD` lists nothing, or only `HANDOFF.md`;
   - `git status --short` shows no changes outside `HANDOFF.md`, which is normally uncommitted;
   - `git hash-object TASK.md` equals `Contract:`.
3. If a check fails, say which and stop. Continue only if the user then explicitly accepts without a current PASS. Uncommitted changes outside `HANDOFF.md` are never part of the acceptance commit.
4. Copy the neutral files byte for byte with `cp` (`Copy-Item` in PowerShell), never retyping them: `.agents/skills/handoff/neutral/TASK.md` to `TASK.md`, and `.agents/skills/handoff/neutral/HANDOFF.md` to `HANDOFF.md`. Then run `uv run --no-project .agents/skills/handoff/scripts/state.py check`, which must report no violations. Without `uv`, use `python3 .agents/skills/handoff/scripts/state.py check`, or `py -3 .agents/skills/handoff/scripts/state.py check` on Windows. If no Python is available, compare `git hash-object` of each copy and its source.
5. Stage both: `git add TASK.md HANDOFF.md`.
6. Print the commands as one block joined with `&&`, with the real names and no AI attribution. The commit states the review's outcome and the reviewing model, as its `Reviewer:` line gives it:

   ```text
   git commit -m "Accept <goal in a few words>" -m "Review: PASS by <tool/model>"
   ```

   Without a current PASS, the second message is `"Review: <recorded outcome> by <tool/model>, not a current PASS. <The user's reason>"`, or `"Review: none. <The user's reason>"` when no review is recorded.

   On the target branch, the block is the commit alone. On a task branch with a remote, it goes on:

   ```text
   git commit -m "..." -m "..." && git push && git switch <target branch> && git pull --ff-only && git merge --ff-only <task branch> && git push && git branch -d <task branch> && git push <remote> --delete <task branch>
   ```

   - `<remote>` is the output of `git config branch.<task branch>.remote`. If it is empty, the branch was never pushed: start with `git push -u <remote> <task branch>`, where `<remote>` is the target branch's remote (for example `origin`).
   - If `git remote` lists nothing, leave out every `git push` and `git pull`.
   - If `AGENTS.md` requires a pull request command at acceptance, insert it right after the first push.
7. If `git merge --ff-only` fails because the target branch moved, the user merges the target into the task branch, reruns the checks, and tries again. Never rebase. If that merge changes other files, the review no longer covers the result: say so.
