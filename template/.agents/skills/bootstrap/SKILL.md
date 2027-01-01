---
name: bootstrap
description: Use once, when adopting this template into an existing project, to draft or reconcile AGENTS.md, CLAUDE.md, TASK.md, and HANDOFF.md from the project's code, documentation, and Git history. Not for new projects or ordinary sessions.
disable-model-invocation: true
---

# Bootstrap

Fit the template's agent files to an existing project without losing anything the project already has.

## Rules

- Create each missing required file (`AGENTS.md`, `TASK.md`, `HANDOFF.md`, `docs/DECISIONS.md`); `newproj doctor` fails without them.
- Every other change to what the project already has (renames, mapping lines, edits, deletions) is a proposal, applied only with the user's approval.
- List every collision, where an existing file, section, rule, or term conflicts with what the template expects. Never resolve one silently.
- Mark conclusions you could not verify with `(unverified)`.
- Do not commit unless the user asks.

## Steps

1. Inspect the code layout, `README`, `docs/`, history (`git log --oneline -30`, `git branch -a`), the build, test, lint, and CI configuration, and existing agent instruction files (`AGENTS.md`, `CLAUDE.md`, `.cursorrules`, `.github/copilot-instructions.md`). If `.copier-answers.yml` is missing, `newproj adopt` has not run: recommend it.
2. Identify the conventions: style, commit messages, branch use, module boundaries, generated or vendored files, and platform constraints.
3. Terminology. Search the instruction files and `docs/` (not `docs/AGENT_PROTOCOL.md`) for the protocol's terms, for example `git grep -n -i -w -E 'tasks?|handoffs?|reviews?|validation|decisions?|accept|acceptance|milestones?' -- <files>`. A different meaning is a collision, for example a `TASK.md` that holds a backlog. Report each with a proposed rename or a mapping line for `AGENTS.md`, for example ``- `docs/development_state.md` describes what is implemented; it is not the protocol's `HANDOFF.md`.``
4. Durable documents. Findings go in the locations `AGENTS.md` names, or to `docs/research/` and `docs/specs/` if it names none. If the project already has a place for them, propose a mapping line under "Where to find more", for example ``- Durable findings: topic documents under `docs/`, which serve as the protocol's `docs/research/` and `docs/specs/`.`` It must be inside the repository; report external stores (wikis, issue trackers) as collisions.
5. Decisions. `docs/DECISIONS.md` is the decision log and is never mapped elsewhere. If it is missing, copy `references/DECISIONS.md` in this skill's folder byte for byte. If the project keeps an ADR directory, propose a pointer to it there.
6. `AGENTS.md`, under about 150 lines. If it exists, keep its content, add the protocol line if it is missing, and propose the rest. Sections:
   - `## Project`: `Name:` and a one-paragraph description;
   - `## Agent protocol`: exactly the line ``At the start of every session, read and follow `docs/AGENT_PROTOCOL.md`.``, then the line ``In OMP, its text is already loaded from `.omp/RULES.md`, so do not open it.``;
   - `## Commands`: single lines starting with `- Build: `, `- Test: `, `- Run: `, and `- Lint and format: `, from the configuration you inspected, or `none`;
   - `## Environment`: only what the repository makes evident (versions, lockfiles, operating systems, names of environment variables but never values, external services);
   - `## Conventions`: from step 2;
   - `## Project-specific rules`: including `- Commits: ` (who makes them) and `- Always formal tier: ` (areas that always need extra care), which are the user's decisions;
   - `## Where to find more`: `TASK.md`, `HANDOFF.md`, `docs/AGENT_PROTOCOL.md`, `docs/DECISIONS.md`, other key documents, and the approved mapping lines.
7. `CLAUDE.md` starts with the lines `@AGENTS.md` and `@docs/AGENT_PROTOCOL.md`. Create it, or add what is missing at the top.
8. `TASK.md` and `HANDOFF.md`. If an existing one is not the protocol's, propose a rename and wait for approval. Otherwise copy them byte for byte from `.agents/skills/handoff/neutral/`. Only if the user asks for a tracked task, write them as the `handoff` skill describes.
9. Hygiene. Report, but do not create or edit:
   - a missing general LF rule: `git check-attr text eol -- probe probe.txt .probe dir/probe.zzz` should show `text: auto` (or `set`) and `eol: lf` for every path, as `* text=auto eol=lf` in `.gitattributes` gives. If committed files would change (`git ls-files --eol` shows `i/crlf` or `i/mixed`), the fix needs its own commit with `git add --renormalize .`;
   - missing `.gitignore` entries: `.env`, `.env.*`, `!.env.example`, and `context.md` (`git check-ignore --no-index <path>` tests them).
10. Report the files you created or changed, the collisions, the proposals awaiting approval, the hygiene findings, and every `(unverified)` item.
