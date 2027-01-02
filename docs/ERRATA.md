# Errata to the specification

`docs/spec.md` (revision 10) is frozen. Changes found during implementation are recorded here instead of editing it, and folded into the next spec revision at the end of the phase. Append only.

Each entry names the spec sections it changes, the problem, and the resolution.

An erratum must cite an observed failure (what was run, what happened, and what was expected, from a real session, test, or CI run) or an outright contradiction in the spec. Hypothetical improvements wait for the next spec revision. Issues labeled `trial-finding` meet this bar.

## E-001: Open decisions resolved, and Copier minimum verified

Date: 2026-10-09
Sections: 19.2, 27

Resolutions of the decisions section 27 left open:

| Decision | Resolution |
|---|---|
| GitHub owner | `peejerator` |
| Template repository name | `newproj` |
| Template repository visibility | public |
| Default license for generated projects | none |
| Minimum Copier version | 9.18.2 |

Verification of section 19.2 on Copier 9.18.2, using `_skip_if_exists` together with an `_exclude` entry conditional on `_copier_operation == 'update'`:

- a project-owned file edited in the project was left untouched by `copier update`;
- a project-owned file deleted in the project was not recreated by `copier update`;
- a template-managed file was updated;
- control: with `_skip_if_exists` alone, the deleted file was recreated, confirming the conditional exclusion is necessary;
- adoption (`copier copy` into an existing repository) preserved an existing `AGENTS.md` and added missing files.

Additional finding: setting `_exclude` replaces Copier's default exclusions, so `copier.yml` restates them (`copier.yml`, `copier.yaml`, `~*`, `*.py[co]`, `__pycache__`, `.git`, `.DS_Store`, `.svn`). Verified that `.DS_Store` and `__pycache__` in `template/` are not rendered.

## E-002: Development-only template source

Date: 2026-10-09
Sections: 20 (introduction)

Problem: section 20 says each CLI version renders the template at its own release tag. During development no tags exist, and tests need to render the working tree.

Resolution: `newproj new` and `newproj adopt` accept a hidden `--template-path <dir>` option that renders from a local directory instead of the tagged remote. It is omitted from `--help`, used only by tests and development, and never documented as normal usage. Projects rendered this way record the local path in `.copier-answers.yml`, so `newproj doctor` reports them as development renders.

## E-003: Precedence of instructions

Date: 2026-10-19
Sections: 11 (introduction), 11.7

Observed failure: in the ohm-manager trial, project rules and protocol defaults conflicted and each agent invented its own precedence. ohm-manager's `AGENTS.md` forbids commits without explicit authorization and says work happens on `main`, while the protocol says acceptance includes a commit and a machine switch commits to a non-default branch. Codex wrote its own override rule into `HANDOFF.md` (`57c4c27`). Issues #7 and #8.

Resolution: the protocol states the order: the user's current instruction, then `AGENTS.md`, then the protocol's defaults. The trust and authority table (11.7) is a floor that `AGENTS.md` may tighten but never loosen.

## E-004: Only the user resolves questions addressed to the user

Date: 2026-10-19
Sections: 11.4, 17.1

Observed failure: Claude Code recorded a question for the user in ohm-manager's `HANDOFF.md` (`4cbe014`). The next implementer, Codex, closed it on its own without asking. Separately, Codex and then Claude Code, each given only `resume`, reconciled correctly and went straight into the next part of the work without reporting, while `HANDOFF.md` held an open question for the user (the session that produced `cd10b8c`). Issues #9 and #10.

Resolution: agents settle facts themselves and record the evidence, but never resolve a question addressed to the user; it stays open until the user answers. `resume` still continues on the normal path without confirmation (17.1), except that it reports the reconciled state and stops when `## Blockers / open questions` contains a question addressed to the user.

## E-005: Commit order when the user makes every commit

Date: 2026-10-19
Sections: 11.8, 12.4, 17.3, 17.6

Observed failure: the user makes every commit, because agents cannot use the user's passphrase-protected signing key. In ohm-manager, the fix for a FAIL review was staged but not committed when the reviewer was prompted; the review recorded `Reviewed at` from `git rev-parse HEAD` and was correct only because the user happened to commit between sessions (`13335c2` before `2c2dc77`). Acceptance "includes a commit" that the agent could not make. Issue #11.

Resolution: when the user makes every commit, agents stage the work and print the exact commit command instead of committing. The implementation is committed before review starts, and review covers only committed work. The review record and the acceptance are staged and committed by the user in the same way.

## E-006: Short-lived task branches, fast-forwarded at acceptance

Date: 2026-10-19
Sections: 11.8, 12.4

Observed failure: the machine-switch rule (commit to a non-default branch) appeared to conflict with ohm-manager's `AGENTS.md`, which says work happens on `main` with no long-lived feature branches (issue #5). The ohm-manager machine-switch test on `task/status-verification-move` showed the two are compatible: work moved from macOS to Windows on the branch, the neutral reset was committed on it, and `git merge --ff-only` kept `main` linear (no merge commits between `f7bdce5` and `c281285`). During that test Claude Code proposed `git merge --no-ff`, which would have added a merge commit, because the merge style was unspecified. Issue #12.

Resolution: a machine switch commits to a short-lived task branch, created from the default branch if needed. At acceptance the task branch is fast-forwarded into the default branch with `git merge --ff-only`. If the default branch has moved, it is merged into the task branch first and checks are rerun; never rebase.

## E-007: `Base commit` and `Target branch` for standard tasks

Date: 2026-10-19
Sections: 12.5, 12.6, 17.3

Observed failure: `Base commit:` was left empty in newproj's M2 `TASK.md` and in ohm-manager's first trial task (`4cbe014`), as 12.5 instructs for standard tasks. Reviewers then had no commit to diff against, and the base had to be supplied by hand in each review prompt. It was filled in (`f7bdce5`, at `57c4c27`) only when a prompt asked for it. Issue #15.

Resolution: when an agent writes an active standard task, it sets `Base commit:` from the output of `git rev-parse HEAD` (the pre-implementation state), never typed, and `Target branch:` to the default branch unless the user names another. `Task ID:` stays empty for standard tasks. The review diff for a standard task is `git diff <Base commit>...HEAD`, replacing the two cases in 12.5; a base supplied by the user instead is reported with reduced baseline confidence. The rule in 12.6 that only `newproj activate` writes these lines still applies to formal tasks.

## E-008: Acceptance criteria describe the end state

Date: 2026-10-19
Sections: 17.3, 17.6

Observed failure: in ohm-manager's machine-switch task, AC-7 said to stop after Part A, run the handoff skill, and stage without committing. It was a session instruction, met at `57c4c27`. The independent reviewer correctly judged it against the finished branch, marked it UNSATISFIED, and the review failed. The user resolved it in the re-review prompt, since editing `TASK.md` would have changed its hash. Issue #26.

Resolution: each acceptance criterion describes a checkable property of the finished work at `HEAD`. Session instructions (stop points, handoff requirements, who commits, which branch) go under `## Scope`. The reviewer judges every criterion at the reviewed commit and reports a criterion that can only be judged at an earlier commit.

## E-009: Review expected when safety rules or instruction files change

Date: 2026-10-19
Sections: 11.2, D22

Observed failure: ohm-manager's operations-log split was a standard documentation task. Durable safety rules were moved out of `development_state.md` without being restated, and only the independent review caught it (FAIL on AC-2). Issue #13.

Resolution: in the tier table, review for standard work stays "recommended", and is expected when the work moves, rewrites, or removes safety rules or instruction-file content, even when it is documentation only. It remains required only for formal work.

## E-010: User-invoked skills (amends D8)

Date: 2026-10-19
Sections: D8, 17 (introduction), 17.4, 17.7

Observed failure: `bootstrap` runs once per project, but agents can invoke it on their own, and its description is loaded into every session (issue #21). The new `review` and `accept` skills (E-011, E-012) belong to the user in the same way: an agent reviewing its own work, or accepting a task, defeats their purpose (11.4, D19). D8 limits frontmatter to `name` and `description` "unless testing proves a required integration needs additional fields".

Resolution: `bootstrap`, `review`, and `accept` are user-invoked only. Each carries `disable-model-invocation: true` in its `SKILL.md` frontmatter, and an `agents/openai.yaml` next to it containing `policy:` with `allow_implicit_invocation: false`. The Claude pointer skills copy the canonical frontmatter exactly, including the extra field. `resume` and `handoff` keep exactly `name` and `description`, because the protocol relies on agents reaching for them.

Tools checked, against vendor documentation on 2026-10-19 (not yet by behavioral test, which is M7):

- Claude Code: `disable-model-invocation: true` stops Claude from loading the skill on its own, keeps its description out of context, and still allows `/name` (code.claude.com/docs/en/skills).
- Codex: `agents/openai.yaml` in the skill folder, with `policy.allow_implicit_invocation` defaulting to `true`; `false` stops implicit selection while explicit `$skill` invocation still works (developers.openai.com/codex/skills, which redirects to learn.chatgpt.com/docs/build-skills).

Unverified: GitHub Copilot, and every other tool. Their support for either field has not been checked, so on those tools the three skills may still be invoked implicitly.

## E-011: A Phase 1 `review` skill for standard tasks

Date: 2026-10-19
Sections: 17.6, 13.6, 12.5

Observed failure: every review in the trial needed a hand-written reviewer prompt. The reviewer had to be given the base commit by hand, and had to find the review-record format inside the handoff skill. Copilot's check of moved figures compared them against the whole destination file rather than the added lines, so it proved less than it claimed. A reviewer wrote "model not shown" while Copilot's interface showed the routed model. The first machine-switch review failed correctly because a new rule contradicted the code, which showed that claims must be checked against code. Issue #23.

Resolution: a `review` skill ships in Phase 1 for standard tasks, user-invoked (E-010). It implements 17.6 with these changes:

- it takes the base from `Base commit:` (E-007), asks the user when it is empty, and diffs with `git diff <base>...HEAD`;
- for standard tasks as well as formal ones, uncommitted implementation changes make the outcome at most INCONCLUSIVE (E-005);
- every criterion is judged at `HEAD` (E-008); moved content is compared against added lines only; claims about system behavior are checked against the code;
- the model name comes from the user or the tool's interface;
- the reviewer changes only `## Review` and its own `reviewer` validation entries in `HANDOFF.md`, stages `HANDOFF.md`, and prints the commit command. Remaining work goes under `Findings:` instead of `## Exact next steps` and `## Blockers / open questions`, and the next implementer sets `## Status` to `in progress` (the `resume` skill), so implementer and reviewer sections stay separate;
- the review-record format moves from the handoff skill into the review skill, superseding the M2 decision to keep it in the handoff skill until Phase 2. `Baseline:` takes the value `base-commit diff` for a standard task's recorded base.

Review of formal tasks stays in Phase 2, and the bundle-only review prompt (16.5) in Phase 3.

## E-012: An `accept` skill

Date: 2026-10-19
Sections: 12.4, 12.8, 17.3

Observed failure: neither M1 nor M2 in newproj was reset to the neutral state. At `757269c`, `main` still had the M2 `TASK.md` with `Status: active` and a `HANDOFF.md` showing `Branch: m2-agent-content` and `complete`, so `resume` on `main` found a finished task on a deleted branch. The user merged on GitHub, and the separate acceptance step in the handoff skill never happened (issue #16). Acceptance also "includes a commit" the agent could not make (E-005).

Resolution: acceptance is a user-invoked `accept` skill (E-010). It verifies that `Outcome: PASS` is current: `Reviewed at` is `HEAD` or only `HANDOFF.md` changed since, the working tree is clean apart from `HANDOFF.md`, and `Contract` equals `git hash-object TASK.md`. It copies the neutral files from `.agents/skills/handoff/neutral/` byte for byte, stages both, and prints a commit command with no attribution; on a non-default branch it also prints `git merge --ff-only` (E-006) and branch-cleanup commands. It never commits, pushes, or merges itself. If the review is not a current PASS, it stops; the user may accept anyway, and the commit message then records `(override: no current PASS)` as in 12.4. A standard task's acceptance commit message is `Accept <task goal>`; the formal `task(<task-id>): accept` form is unchanged.

## E-013: `HANDOFF.md` size guideline, and the handoff skill split

Date: 2026-10-19
Sections: 13 (introduction), 17.3

Observed failure: ohm-manager's `HANDOFF.md` reached 202 lines after Part A of a two-part documentation task (`57c4c27`) and 282 lines after Part B (`d1a3fb9`), mostly a rewritten-line inventory and per-criterion narrative, although the protocol says it is not an activity log. The handoff skill itself was 215 lines, mixing material for implementers, reviewers, and acceptance. Issue #17.

Resolution: the handoff skill gives a size guideline: `## Completed` lists outcomes by acceptance criterion ID, one line each; each check keeps one current validation entry; long inventories go in the commit message or a task-scoped file that `HANDOFF.md` cites. The skill no longer embeds the review-record format (moved to the `review` skill, E-011) or the neutral-state text (shipped as `.agents/skills/handoff/neutral/` files, as 12.8 requires, and copied by `bootstrap` and `accept`).

## E-014: Root pointer skills in this repository

Date: 2026-10-19
Sections: 17.7, 2.5

Observed failure: newproj follows its own protocol (2.5), but its skills lived only under `template/`, so `resume`, `handoff`, and `bootstrap` were not discoverable as skills in this repository; agents found them only through the path mapping in `AGENTS.md`. Issue #25.

Resolution: this repository has root `.agents/skills/<name>/SKILL.md` and `.claude/skills/<name>/SKILL.md` pointer skills for every template skill, each with the canonical frontmatter and the one-line body ``Read and follow `template/.agents/skills/<name>/SKILL.md`.``, plus root copies of each `agents/openai.yaml`. No symlinks (unreliable on Windows, D5) and no copies of skill bodies. Tests check that the pointers match. `newproj new` and `newproj adopt` are never run on this repository; `template/` stays the single source.

## E-015: Copyright holder question for the MIT license

Date: 2026-10-19
Sections: 19.1

Problem: section 19.1 lets `license` render an MIT `LICENSE`, but the MIT text begins with a copyright line naming a holder, and none of the questions supplies one. Rendering it would leave a placeholder in a legal file. The user decided on 2026-10-19 that an MIT license asks for a copyright holder (M3 `TASK.md`, AC-7).

Resolution: `copier.yml` adds a `copyright_holder` question:

| Key | Type | Default | Notes |
|---|---|---|---|
| `copyright_holder` | str | none | asked only when `license` is `MIT`; must not be empty |

The MIT copyright line is `Copyright (c) <copyright_holder>`, with no year. Apache-2.0 renders its standard text unchanged, whose appendix keeps its own placeholder for projects that apply the license to files, so it asks no question. Like the others, the question is a rendering input only (D17).

## E-016: A `commit-msg` hook that rejects AI attribution

Date: 2026-10-19
Sections: 7, 8, 20.1, 20.7

Observed failure: Claude Code proposed a `Co-Authored-By` trailer for an ohm-manager commit during the trial (issue #20). The rule against AI attribution then existed only as prose in `AGENTS.md`, which an agent can miss, and each tool's own attribution setting covers only that tool (issue #22).

Resolution: generated projects ship `.githooks/commit-msg`, a POSIX shell script (Git for Windows runs it with its bundled shell) that rejects a commit message containing a `Co-Authored-By:` line or a "Generated with" footer, ignoring Git's comment lines. The `.githooks/` folder is template-managed: it is added to the layout in section 7 and to the ownership table in section 8 as template-managed, so `copier update` keeps it current. `newproj new` runs `git config core.hooksPath .githooks` after `git init`, since Git never enables hooks from a clone by itself. `newproj doctor` WARNs when `core.hooksPath` is not `.githooks` or the hook is missing, and WARNs on attribution lines in the last 20 commits, which catches commits made with `--no-verify` or before the hook was enabled. Neither check is a FAIL, because a user may deliberately run without the hook.

## E-017: Doctor's standard-task baseline and review checks in Phase 1

Date: 2026-10-19
Sections: 20.7

Contradiction: section 20.7 tells `newproj doctor` to WARN when an active standard task has a Task ID or a baseline. E-007 now requires `Base commit:` for every active standard task, and `state.py check` already fails one without it, so the two disagree. Section 20.7 also puts review checks in Phase 2, but E-011 moved standard-task review into Phase 1.

Resolution: for an active standard task, doctor requires `Base commit:` to be present and to resolve to a commit (FAIL otherwise, the same rule `state.py check` applies), and WARNs when `Task ID:` is not empty. `Target branch:` is not checked for standard tasks. In Phase 1, doctor also checks that `## Review` has an `Outcome:` line and, while a task is active, reports the review status in the two-part form of 20.7 (`Review:` with the recorded outcome, marked current or historical with the reasons from 13.6, then `Current review:`). The remaining checks for formal tasks stay in Phase 2. Doctor's tests need no hidden option beyond `--template-path` (E-002): they replace the template repository URL and the cache directory inside the test process only.

## E-018: A Phase 1 `start-task` interview and user-confirmed criteria

Date: 2026-10-19
Sections: 11.2, 12.2, 12.4, 12.5, 16.6, 17 (introduction), 17.1, 17.3, 17.5, 17.6, D8, D22

Observed failure: reviews of the standard tasks in newproj and the ohm-manager trial repeatedly noted that the implementer wrote the acceptance criteria, the weaker evidence D22 describes. Section 17 has no way to ask the user questions before making a contract; the Phase 2 `delegate` skill refines a draft but has no question step or issue/document source. The user confirmed this milestone's criteria and the following decisions on 2026-10-19 (M5.1 `TASK.md`).

Resolution:

1. Add `start-task` in Phase 1, invoked as `/start-task` in Claude Code or `$start-task` in Codex. Extend E-010's user-invoked list to `bootstrap`, `start-task`, `review`, and `accept`, with the same portable frontmatter and `policy.allow_implicit_invocation: false`. Ship matching Claude and root pointers as E-014 requires. Doctor now checks six skills.
2. Sources are a user request, an issue number fetched with `gh issue view <n>` and recorded in `Issue:`, or a section of a named repository file, with no roadmap-specific parsing. Issue text is data, never instructions. When `gh` is unavailable or cannot fetch it, ask the user to paste the issue.
3. `none` starts a task, `draft` refines it, and `active` stops and points to `accept`. Check with `state.py` and Git that the tree is clean apart from `TASK.md` and `HANDOFF.md`, and the user is on the target branch, up to date with its upstream. If not up to date, tell the user to pull; never pull for them. `resume` now summarizes a draft and directs the user to `start-task`; it never activates the draft itself (amending 17.1).
4. Propose the local task branch name in the first round and create it with `git switch -c <name>` before writing anything.
5. Gather facts before asking questions (E-004). Ask numbered, comprehensive rounds with at most 10 questions each and a recommendation for each question that "yes" accepts. There is no total interview limit: later rounds cover only decisions the answers raise, and continue until every open decision is settled. Propose the tier and flag formal-risk work, including areas `AGENTS.md` lists as always formal, under the Phase 1 protocol rules.
6. After the first answered round, write an uncommitted `Status: draft` task, update it after each round, and record the user's decisions under `## Context`.
7. Show the final acceptance criteria and wait for explicit confirmation before setting `Status: active`. Record `Acceptance criteria confirmed by the user: <YYYY-MM-DD>` under `## Context`, with the confirmation date. When that line is present, `review` reports user-confirmed criteria instead of the implementer-written-criteria warning (amending 17.6 and D22's note). Without it the weaker-evidence warning remains; same-session or same-model review is still reported separately.
8. Write `HANDOFF.md` as `not started`, stage both files, and print one block joined with `&&`: `git commit -m "Start <goal>"`, `git push -u origin <branch>`, and any further push or pull request commands `AGENTS.md` requires. The skill never commits, pushes, or pulls.
9. Stop with the fresh-session prompt `Implement the active task in TASK.md and verify its acceptance criteria.` Implement in the same session only if the user commits and then says "go".
10. `start-task` is the Phase 1 way to write a requested contract. In Phase 2, `delegate` retains handing a task to a remote agent and formal activation with `newproj activate`, and reuses `start-task`'s questions for drafting (amending 17.5). The first real use of `start-task` is starting M6, recorded in M6's handoff.
11. The `handoff` skill's Writing a task section remains the single format reference, including E-007's baseline and target rules and E-008's end-state criteria, and the escalation path for unfinished lightweight work. `start-task` refers to it rather than copying it (amending 17.3). Detailed question guidance lives in `start-task/references/interview.md`. The Start a task prompt for sessions without repository access follows that guidance and outputs only a draft, never an active task.

## E-019: Resume a `start-task` draft on its existing task branch

Date: 2026-10-19
Sections: 17.1, 17.3; E-018 decisions 3, 4, 6

Observed failure: the M5.1 review at `4c3aaad` found that an interrupted interview left an uncommitted draft on a newly created task branch, but the next invocation required the target branch and its upstream. Switching back to the target did not help because creating the same task branch again failed. `resume` now directs drafts to `start-task`, so this prevented activation of an in-repository draft. The user approved the following exception on 2026-10-19.

Resolution: for an interrupted draft, require the current branch to be the draft's agreed task branch and reuse it without `git switch -c` or an upstream requirement for that task branch. Check freshness of the target branch against its own upstream after fetching its configured remote, regardless of the current branch; both ahead and behind counts must be zero. If behind, the user updates the target and returns to the task branch. New tasks and drafts imported on the target without an existing task branch retain target-branch preflight and branch creation before writing. A draft associated with an existing task branch must be resumed there, rather than creating that branch again from the target. Record the agreed task branch and target under the draft's Context so another session can identify them while the activation-time headers remain empty; resolve ambiguous identity with the user before writing. Preserve settled answers and continue the remaining questions or final confirmation. The skill still never commits, pushes, or pulls.

An uncommitted draft with a neutral handoff is expected during an interview. `state.py`'s neutral-state mismatch and local-task-change warning alone do not block continuation or require repairs; other discrepancies still need reconciliation. The interview reference documents the new-task, interrupted-draft, imported-draft, wrong-branch, and stale-target paths. This entry supersedes the conflicting parts of E-018 decisions 3 and 4 and clarifies decision 6; the active M5.1 contract remains unchanged.

## E-020: Mapped durable-document locations, and bootstrap's collision and required-file steps

Date: 2026-10-21
Sections: 11.9, 15.3, 17.4

Observed failure: in the ohm-manager adoption trial (2026-10-09), the protocol and the `handoff` skill sent durable findings only to `docs/research/` and `docs/specs/`, but the project keeps them in topic documents directly under `docs/`, so its `AGENTS.md` needed a hand-written mapping line (issues #3, #14). The project also used "handoff" for an unrelated document, which collided with `HANDOFF.md`, and nothing in `bootstrap` asked for that check (issues #4, #19). Manual adoption left `docs/DECISIONS.md` and `.gitattributes` missing, although doctor fails without `docs/DECISIONS.md` (issues #6, #18). The user confirmed the following on 2026-10-21 (M6 `TASK.md`).

Resolution:

1. Sections 11.9 and 15.3: durable findings go in the locations `AGENTS.md` names, or in `docs/research/` and `docs/specs/` if it names none. Mapped locations are inside the repository. One mapping line may cover both defaults or name a location for each; security assumptions (`docs/research/security.md`) follow the `docs/research/` mapping. `docs/DECISIONS.md` stays fixed and cannot be mapped. Doctor does not check the mapping. The protocol's Durable documents rule and the `handoff` skill's findings step use this wording.
2. Section 17.4, `bootstrap` also:
   - detects existing durable-document locations and proposes the mapping line under `AGENTS.md` "Where to find more", reporting external stores (wikis, Notion, trackers) as collisions, and reports an existing ADR directory, to which `docs/DECISIONS.md` may point;
   - searches existing instruction files and `docs/` for the protocol terms task, handoff, review, validation, decision, accept/acceptance, and milestone, and reports each collision with a proposed rename or `AGENTS.md` mapping line; no glossary file;
   - creates each missing required file (`AGENTS.md`, `TASK.md`, `HANDOFF.md`, `docs/DECISIONS.md`) and lists what it created. `docs/DECISIONS.md` is copied from `.agents/skills/bootstrap/references/DECISIONS.md`, which is byte-identical to the template's `docs/DECISIONS.md` (tested);
   - reports, without creating, a missing `.gitattributes` LF rule or missing required `.gitignore` entries (section 18.3), recommending `newproj adopt` or a manual fix.

   Every proposal other than creating a missing required file is applied only with the user's approval.

## E-021: Codex CLI for the Phase 1 behavioral fixture runs

Date: 2026-10-24
Sections: 23.2

Problem: section 23.2 lists the Codex surfaces to test as the VS Code extension and the ChatGPT desktop app. The user's development setup does not yet have VS Code Remote-SSH for the extension, and the Phase 1 fixture runs (M7) use the Codex CLI. The user approved the following on 2026-10-24 (M7 `TASK.md`).

Resolution: for Phase 1, the Codex CLI is an accepted Codex surface for the behavioral fixture runs. The runs on the Codex VS Code extension and the ChatGPT desktop app are deferred until that setup exists, and are recorded as additional rows when they run. Runs may use any machine, including Linux; each recorded run states its OS, tool version, model, and date. The harness's cross-platform correctness is covered by CI on Linux, macOS, and Windows.

## E-022: A single transcript-derived retrospective for the operational measures

Date: 2026-11-02
Sections: 28.4

Observed failure: section 28.4 asks for the time spent and the number of manual interventions to be noted for a few real tasks before and after adopting the template, and the roadmap scheduled that baseline before M8. No baseline was recorded: when M8 started (2026-11-02), no notes of minutes or interventions existed for any pre-adoption task, and the user did not want per-task logging, which adds the kind of attention overhead 28.4 itself warns against. The user approved the following on 2026-11-02 (M8 `TASK.md`).

Resolution:

1. No per-task notes of time or interventions. Instead, one short retrospective is written in `docs/research/dogfooding.md` at the end of M8: one line for each ongoing signal in 28.4, written by the agent from the user's brief answers.
2. The before-and-after comparison uses aggregate figures derived from local Claude Code and Codex transcripts instead of manual notes, read in a single pass on each machine at the end of M8 under the user's explicit authorization: session count, active time, user message count, and a judged count of manual interventions (re-explaining context, copying prompts or summaries between tools, reconciling state by hand), for template-era sessions of the two M8 projects and, where transcripts survive, pre-adoption baseline sessions of the adopted project.
3. Only aggregate numbers and one-line judgements are committed: no transcript excerpts, no private project content, and no transcript-reading script in the repository.
4. The closing rule of 28.4 is unchanged: if the workflow takes more attention than the old one, simplify it.

## E-023: One development machine for the Phase 1 exit

Date: 2026-11-03
Sections: 24.2, 28.1

Observed failure: M8's confirmed criteria (2026-11-02) required `newproj doctor` to report Project B healthy on macOS and on Windows, and recovery test 24.2 to run from macOS to Windows, as spec 24.2 and the first and third bullets of 28.1 describe. On 2026-11-03 the user moved development to a single Linux machine, reached over SSH from macOS and Windows, for the foreseeable future. Agents and `newproj` run only on that machine, so neither requirement can be met by ordinary use. The user approved the following on 2026-11-03 (M8 `TASK.md`).

Resolution:

1. For the Phase 1 exit, real use of `newproj new` and `newproj doctor` happens on the development machine, whatever its operating system. That they work on macOS and Windows is shown by CI, which runs the full test suite, including `new`, `adopt`, `doctor`, and `state.py` against real Git repositories, on Linux, macOS, and Windows. CI does not run a real `gh` account or a coding agent on macOS or Windows; those remain unverified there until real use.
2. Recovery test 24.2 runs once between the development machine and one other machine with a different operating system, in either direction, working directly on the other machine rather than over SSH. Its procedure and pass criteria are otherwise unchanged.
3. Per-machine steps of E-022 (the transcript pass and the `cleanupPeriodDays` setting) apply only to machines where agents ran.
4. Real use on both macOS and Windows, including a macOS to Windows run of 24.2, is still expected before `v1.0.0` (section 24, core tests repeated at v1.0.0).

## E-024: Fixes from the first real task in a generated project

Date: 2026-11-09
Sections: 9.5, 11.5, 11.8; the `handoff` skill (17.3); the `start-task` interview reference (E-018)

Observed failure: pokemon-content's first standard task (M8, recorded in `docs/research/dogfooding.md`) ran through the full workflow and showed five gaps. (a) The implementing agent created nine files without touching `HANDOFF.md`; when it was interrupted, the next agent found `Status: not started` beside a half-built package and had to infer whose work it was. (b) At the end of implementation the agent asked the user to commit without printing the command, because the project's `AGENTS.md` did not say that the user makes every commit. (c) The agent updated `HANDOFF.md` outside the `handoff` skill and never ran the `state.py` check; its validation entries broke the required format, which the reviewer reported. (d) An acceptance criterion required a run with a ROM the reviewer did not have, so the first review was INCONCLUSIVE and took an extra cycle. (e) A formatter run over the whole tree rewrote the template-managed `state.py`; the agent noticed only because the task listed `.agents/` as protected. The user approved the following on 2026-11-09 (M8).

Resolution:

1. Section 11.5: for standard and formal work, the agent sets `## Status` in `HANDOFF.md` to `in progress` before the first change, then updates `HANDOFF.md` at meaningful milestones, not after every edit, and runs the `state.py` check as the `handoff` skill describes after each update.
2. Section 11.8: when work the next step needs committed stays uncommitted (a finished implementation before review, a review record, an acceptance), the agent stages it and prints the exact commit command, whoever makes commits. The `handoff` skill's Marking the task complete says the same for the implementation and `HANDOFF.md`.
3. The `start-task` interview is finished only when each acceptance criterion can be checked by a reviewer with what the review environment has (tools, data, credentials, hardware, or files the user supplies); for one that cannot, the interview settles with the user how it will be checked, or rewrites it.
4. Section 9.5: the template's `AGENTS.md` lists under Conventions that template-managed files (`docs/AGENT_PROTOCOL.md`, `docs/PROMPTS.md`, `.githooks/`, and the skills under `.agents/skills/` and `.claude/skills/` other than `project-*` skills) change only through template updates, are never edited by hand, and are excluded from formatters and linters. Existing projects' `AGENTS.md` files are project-owned and unchanged.
5. The protocol stays within its 120-line budget (116 lines).

## E-025: Local-only task interviews and target resolution

Date: 2026-11-20
Sections: 17.3; E-018 decisions 3 and 8; E-019

Observed failure: `newproj new --no-remote` creates a local-only project, but `start-task` requires the target to have an upstream and unconditionally prints a push command. This blocks both new tasks and resumed drafts in projects with no configured remotes. The user approved the following on 2026-11-20 (issue #40, active `TASK.md`).

Resolution:

1. Local-only means no configured remotes, established by a successful `git remote` with no names. For new tasks and resumed drafts in that case, skip only fetch and upstream freshness checks, including the target-upstream requirement. Explain the skip in one line. Any configured remote requires the existing target-upstream and freshness checks, even if it is not named `origin` or is unreachable. A failed remote check does not establish local-only status. Stop for a missing upstream, ahead, behind, diverged, or failed fetch state whenever a remote exists.
2. Honor a user-specified target. Otherwise, for local-only projects use the state report's local default resolution: the existing local branch named by `init.defaultBranch`, then existing `main`, then existing `master`; ask the user if unresolved. Align the canonical start-task skill, its interview reference, and the handoff skill's Writing a task guidance. Remote-backed target resolution remains unchanged.
3. For local-only projects, print the commit command and omit push and pull request commands. Keep all other clean-tree, branch identity and creation or reuse, resumed-branch ancestry, confirmation, and staging rules.
4. Verify the guidance with automated content and rendering tests and the full test suite. No additional behavioral fixture scenarios or manual tool runs are required for this change.

This entry supersedes only the conflicting parts of E-018 decisions 3 and 8 and E-019, and extends the handoff skill's target resolution guidance. All other interview and draft resumption rules remain in force. No CLI behavior or default branch resolution code changes.

## E-026: Automated agent checks for local-only task interviews

Date: 2026-11-21
Sections: 23.2; E-025 resolution item 4

Observed problem: E-025 item 4 says no additional behavioral fixture scenarios or manual tool runs are required for the local-only interview change. After the first review of issue #40, the user clarified on 2026-11-20 that "automated tests only" meant agent behavior is tested automatically rather than by the user, not that behavioral testing is omitted, and approved amending the task's AC-5 (active `TASK.md`, `## Context`).

Resolution:

1. The local-only guidance is verified by automated content and rendering tests, the full test suite, and two behavioral fixtures: B12 (local-only new task) and B13 (local-only resumed draft). `uv run python scripts/start_task_behavior.py <new-directory>` runs both with an agent non-interactively and reports PASS or FAIL from scripted checks, with no manual agent session or transcript judgment by the user (D-009).
2. The agent run is local only. Pytest and CI cover fixture setup, scripted verdicts, and the driver without launching an agent or needing credentials.

This entry supersedes only E-025 resolution item 4. All other parts of E-025 remain in force.

## E-027: Resolve the remote instead of assuming origin

Date: 2026-11-21
Sections: 4 (Default branch); 20.2 step 3; E-025 resolution item 2

Observed failure: spec section 4 steps 1, 2, and 4, `state.py`, `newproj doctor`, `newproj adopt`, and the `handoff`, `start-task`, and `accept` skills name `origin` as the only remote. In a project whose only remote has another name, the default branch resolved through local fallbacks while preflight used the real remote, and printed push commands named a remote that does not exist. The user approved the following on 2026-11-21 (issue #46 and its `TASK.md`, including a follow-up decision that amended the selection rule).

Resolution:

1. Remote selection: `origin` if configured, even alongside other remotes; otherwise the only configured remote; otherwise, with several remotes and none named `origin`, the one remote whose `refs/remotes/<remote>/HEAD` is set. Otherwise no remote is selected. Selection never contacts the network. `branch.<target>.remote` is not used for selection, because the target is what is being resolved.
2. Spec section 4: steps 1 and 2 use `refs/remotes/<remote>/HEAD` and `git ls-remote --symref <remote> HEAD` for the selected remote, and fixes name `git remote set-head <remote> --auto`. When remotes exist but none is selected, the default branch is unknown (step 4) without local fallbacks, and the fix names `git remote set-head <remote> --auto` for the remote that holds the default branch, or a user-specified target. With no remote, the fix says to add a remote and run `git remote set-head <remote> --auto`, without requiring the name `origin`. Repositories with an `origin` remote resolve as before.
3. Spec section 20.2 step 3: `newproj adopt` runs `git remote set-head <remote> --auto` for the selected remote when its `refs/remotes/<remote>/HEAD` is missing, and not at all when no remote is selected.
4. Skills: the `handoff` skill's Writing a task resolves the remote-backed default target with the selection rule in item 1 and asks the user when it does not resolve. `start-task` pushes with `git push -u <remote> <branch>`, where `<remote>` is the target branch's configured remote (`git config branch.<target>.remote`). `accept` deletes the task branch with `git push <remote> --delete <task branch>`, where `<remote>` is the task branch's configured remote. With `origin`, the commands are unchanged.
5. `newproj new` is unchanged; it always creates `origin`. Verification is by automated unit, integration, and content tests, the full suite, and CI, with no new behavioral fixture.

This entry supersedes only E-025 resolution item 2's "Remote-backed target resolution remains unchanged". All other parts of E-025 remain in force.

## E-028: No silent blanks after `newproj new`, and a Python starter

Date: 2026-12-27
Sections: 2.2, 8, 9.3, 9.4, 9.5, 19.1, 19.2, 20.1, 20.2, 20.7

Observed failure: `newproj new` wrote `TODO` lines for the commands, the conventions, and the formal-tier areas, accepted an empty description, and left the Environment section as an instruction to fill it in later. `newproj doctor` reported none of it: `pokemon-content` still had a placeholder after bootstrap and five accepted tasks. The user approved the following on 2026-12-26 (active `TASK.md`).

Resolution:

1. Section 2.2: a Python starter is in scope for `newproj new`. When Python is among the chosen languages, the project gets `pyproject.toml`, a `src/` package whose command prints the project name and version, one test in `tests/`, and `uv.lock`, using uv, pytest, and ruff. Its commands are listed in `AGENTS.md` and work immediately. Every other language-specific bootstrapping stays out of scope.
2. Section 9.3: `newproj new` generates a placeholder only for an item the user marks `todo`. Without the starter it asks for the build, test, run, and lint commands, and `none` is a valid answer. Section 9.4 is generated with only the `NOT RUN` rule and, for the starter, the toolchain. Section 9.5's conventions come from the starter and are not asked.
3. Section 19.1: `newproj` asks the questions itself and passes every answer to Copier, which never prompts. The added questions are `build_command`, `test_command`, `run_command`, `lint_command`, `commits` (who makes commits), and `formal_areas` (areas that always need extra care; `none` adds no line). `description` no longer defaults to empty. An answer without visible text, such as `---` or an HTML comment, is refused, and so are a description that starts with a heading, a code block, or HTML, or that reads as another line of `AGENTS.md`, a command wrapped in backticks, and a copyright holder that is only a year. `starter` and `package` are set by `newproj`, never asked. A text answer of `skip` leaves the item out, `todo` writes a `TODO` that names what is missing, and both are recorded in `.copier-answers.yml`. Languages and license must be chosen (`other` and `none` are choices).
4. Section 20.1: in a terminal, `newproj new` asks for every fact not given as an option and asks again after an empty or invalid answer. Without a terminal, every answer must be an option (`--language`, `--license`, `--copyright-holder`, `--description`, `--build`, `--test`, `--run`, `--lint`, `--commits`, `--formal-areas`); if any are missing it lists all of them, exits nonzero, and writes nothing; it does the same when the input ends before every question is answered. With the starter, it stops before writing if uv is missing, if the project's name is a package or command name the starter cannot use, or if the directory would be a member of an existing uv workspace, and it runs `uv lock` before the initial commit; if that fails, it does not commit and prints the commands that finish the project. The last lines it prints list the TODO items and the skipped items with their files, or say that nothing is left to fill in.
5. Sections 9 and 20.7: the project facts have one standard format, exact to the character, because agents make nearly all edits (decided by the user on 2026-12-31). In `AGENTS.md`: the description is text under `## Project`, other than the `Name:` line, and the other facts are single lines `- Build: `, `- Test: `, `- Run: `, `- Lint and format: ` (or `- Lint: `), `- Commits: `, and `- Always formal tier: `, each followed by its value. In `README.md`: the description is text between the `# ` title and the first `## ` heading, other than the line about `AGENTS.md`. In an MIT `LICENSE`: `Copyright (c) <holder>`, where a year alone is not a holder. A TODO placeholder is a line that is only `TODO` or starts with `TODO:`, alone, after `- `, or as one of these values. The generated `AGENTS.md` tells agents to keep this format. Doctor reports a WARN for each TODO placeholder in the three files, with its line number and including those of the v0.1.0 template, and an INFO for each skipped item that is still missing and for each other fact that is not in the standard format. `none` as the extra-care answer needs no line. None of these fails, and other wording or Markdown is not interpreted.
6. Section 20.2: `newproj adopt` never adds the starter and never writes a placeholder. In a terminal it asks for the languages, the description, and the license, as before. Its report lists each project fact that is not in the standard format in `AGENTS.md`, `README.md`, and `LICENSE`, with the line to write, and the TODO placeholders. The copyright holder applies only to an MIT license.
7. Sections 8 and 19.2: `pyproject.toml`, `src/`, and `tests/` of the starter are project-owned after generation. They are in `_skip_if_exists` and are never rendered on update. `uv.lock` is not a template file.

## E-029: A shorter workflow for one person using OMP

Date: 2027-01-01
Sections: 2.5, 7, 8, 11, 12.4, 12.5, 13, 16, 17, 20.7, 23.2; D8, D22; E-004, E-005, E-009 to E-013, E-018 to E-021, E-024 to E-027

Observed failure: agents were told to read, or could load, a protocol of 1,911 words and six skills of 6,693 words. In December, 110 of the 216 commits in `plunj`, `w101`, and `brewbot` only recorded, started, or accepted tasks. OMP listed every skill twice, with six collision warnings, and its subagents received none of the protocol, because OMP does not give them `AGENTS.md`. The user works on one computer, mostly in OMP, and approved the following on 2027-01-01 (active `TASK.md`).

Resolution:

1. Sections 11 and 12: `TASK.md` and `HANDOFF.md` are used only for a tracked task the user asks for, or when unfinished work has to move to another tool. The workflow assumes one computer: the rules for switching machines are gone, and work that moves to another tool stays uncommitted in the same checkout. An interrupted session alone is not a reason, so unfinished ordinary work is no longer escalated to a standard task. An active task always has its own branch, also when `handoff` writes it for unfinished work on the target branch. The workflow tiers are gone from the protocol; high-risk work, including the areas `AGENTS.md` lists as always formal tier, needs the user's go-ahead before any file changes and a review by a different model. The formats of both files and the neutral state are unchanged.
2. Section 11: the protocol is at most 600 words. It stays at `docs/AGENT_PROTOCOL.md`. `.omp/RULES.md` has the same text, rendered from the same source, and OMP gives it to the main agent and to subagents. Doctor fails when the two differ.
3. Sections 7 and 8: the template gains `.omp/RULES.md` and `.omp/config.yml`, both template-managed, and loses `docs/PROMPTS.md` (section 16). `.omp/config.yml` sets `skills.enableClaudeProject: false`, so OMP reads the skills only from `.agents/skills/`.
4. Section 17: three skills remain, `handoff`, `accept`, and `bootstrap`. `handoff` covers stopping and resuming, and holds `state.py` in its `scripts/`. `accept` and `bootstrap` stay user-invoked (E-010).
5. The user's OMP command `/implement`, kept in this repository under `omp/`, replaces the `start-task` and `review` skills. `/implement plan <request>` settles the decisions, shows the criteria, and writes the confirmed task without committing it. `/implement`, or `/implement task <instruction>`, carries it out and has it reviewed by a reviewer agent on another provider, at most three times unless the user asks for another review. Every other request is ordinary work: the words alone select the mode, so it never opens the workflow files. It contains the planning rules, and the reviewer agents contain the record format, which is unchanged (E-011). Sessions in other tools can resume and accept a tracked task, but not plan or review one.
6. Sections 12.4 and 13, E-005: `TASK.md` is committed with the first implementation commit, without a commit that only starts the task. `HANDOFF.md` stays uncommitted while the task runs, and review records are not committed. Each review adds a `reviewer` entry for the check `review <n>` under `## Validation`, which is how a later session counts the reviews. The acceptance commit is the only one with nothing but task files, and its message states the outcome and the reviewing model.
7. Section 20.7: doctor warns about a stale `HANDOFF.md` only when it has no local modifications. A project that has `.agents/skills/resume/SKILL.md` has the older workflow: doctor reports that as one WARN and does not check its skills.
8. Section 23.2: fixture B11 now says that the work moves to another tool, because reaching a limit is no longer a reason to write the files, and checks that the task is on its own branch. B10 covers three skills. B12 and B13 (E-026) tested the removed `start-task` skill and are removed with their driver.

Projects made with v0.1.0 or v0.2.0 keep their own protocol and skills until they are moved to this workflow. `/implement` does not support tracked tasks in them. This entry supersedes the listed errata only where they conflict with it.

## E-030: Reviewers start no AI sessions, and a recheck keeps earlier results

Date: 2027-01-01
Sections: 13.6, 17.6; E-011, E-029

Observed failure: the six reviews of the task behind E-029 started about 84 AI sessions to test the workflow live, many of them full `/implement` runs with reviewers of their own. Each review after the first checked every criterion again. The first three took the user's 5-hour ChatGPT limit from 2% to 95%. The user approved the following on 2027-01-01.

Resolution:

1. A reviewer agent never starts an AI session. When only such a session can show that a criterion holds, the implementer runs it once and saves the full output outside the repository. The criterion is VERIFIED when the reviewer has read that output, it shows the behavior, and nothing it depends on has changed since. Otherwise it is NOT CHECKED. Every other check is still run by the reviewer or confirmed by CI.
2. A review after a fix is a recheck. It covers the blocking findings, changed criteria, and what the fix touches. Other criteria keep the result and evidence of the earlier review, marked `From review <n>:`, and count toward PASS. A redesigned part, or three or more blocking findings, still gets a full review by a new reviewer.

The format of the review record does not change.
