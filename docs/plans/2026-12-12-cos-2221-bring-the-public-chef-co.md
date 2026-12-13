# Profiles and a moderator for the council

Plan for a parallel build, kept to one page. Status: closed 2026-12-12;
approved 2026-12-12 (the maintainer's recorded answers stand in for the
approval).

## Goal

Give every council lens a descriptive-name profile under `agents/profiles/`, a
members index with a check, a moderator skill that picks members and runs them as
subagents when a question earns it, and an optional run-record template.
Model-agnostic, files and folders first.

## Success

- `agents/profiles/<lens-slug>/PROFILE.md` exists for all 14 lenses in
  `kitchen/council.md`, each linking its `kitchen/vetting/` record, and
  `agents/profiles/INDEX.md` has one row per member; a check with tests fails on
  any mismatch.
- `.agents/skills/chef-council/SKILL.md` reads as the moderator, and the reading
  order, the council page and the behavior checks agree with it.
- `templates/council-run.md` exists and says it is saved only when the cook asks.
- Every local check passes on each PR; the maintainer merges each PR.

## Human's answers (2026-12-12)

A later agent stands in for the human by reading these. A decision that
contradicts one is a stop. They override his earlier answer to change nothing in
this repository.

- Purpose: descriptive-name profiles under `agents/profiles/`, a members INDEX,
  and a moderator skill that picks members and runs them as subagents when the
  question earns it. Model-agnostic, files and folders first.
- Names: keep the no-names rule (`scripts/check-names.py`). Each profile describes
  an approach, never a person: no biography, signature dish, website or career
  detail that points at a real cook, no text from any private council, no "Built
  from" source lists. Write each profile only from this repository's own
  `kitchen/vetting/` record for that lens.
- Records: lens records stay in `kitchen/vetting/`; each profile links to its
  record.
- Debate is opt-in by judgment: a quick or simple question gets one agent reading
  the relevant profiles. A contested question gets 2 to 5 seats, two rounds, each
  seat a subagent where the tool supports it, one context otherwise. Food safety
  is a constraint, not a seat. No debate during a live cook.
- CI: no GitHub Actions runs. Every commit message carries `[skip ci]`. Run every
  local check before each push: tests, check-council, check-skills, check-names,
  lint, secret-scan, and the chat bundle rebuild.
- Merging: the maintainer merges each PR himself. The driver opens PRs, never
  merges and never waits on GitHub checks.
- Privacy: never name a private repository anywhere. Read each diff for privacy
  before its first push. No household, pantry, equipment, cook-log, private-tool
  or machine-path detail.
- Pieces: the three below, one PR each. Builders at the orchestrator tier; one
  fresh-context review per PR at the same tier or higher.

Owns: `agents/`, `.claude/agents/`, `scripts/check-council.py` or a sibling
check, `tests/`, `chat/`, `.agents/skills/chef-council/`, `AGENTS.md`,
`kitchen/council.md`, `evals/behavior-checks.md`, `templates/council-run.md`,
`method/status-and-versions.md`, `council-runs/`, `scripts/check-profiles.py`,
`docs/plans/`.

## Pieces

| Wave | Piece | Goal | Waits on | Files it may touch | Done when |
| --- | --- | --- | --- | --- | --- |
| 1 | `profiles` | One PROFILE.md per lens from its vetting record, a members INDEX, and a check with tests | nothing | `agents/profiles/`, `.claude/agents/` (optional thin links), `scripts/check-council.py` or a new sibling check, `tests/`, `chat/`, `scripts/build-chat-bundle.sh`, `.github/workflows/ci.yml`, `AGENTS.md` (check list only) | 14 profiles and 14 INDEX rows; the check passes and fails on a planted mismatch in its tests; profiles are in `chat/bundle.md`; `chat/project-instructions.md` under 8,000 characters; every local check green |
| 1 | `council-run-template` | An optional council run-record template, saved only when the cook asks | nothing | `templates/council-run.md`, `chat/bundle.md` | the template exists and says when it is saved; bundle check and every local check green |
| 2 | `moderator-skill` | Rewrite the chef-council skill as the moderator | `profiles` | `.agents/skills/chef-council/`, `AGENTS.md`, `kitchen/council.md`, `evals/behavior-checks.md`, `method/status-and-versions.md`, `chat/` | the skill covers seat choice from INDEX, the single-context versus subagent rule, seat cap 5, two rounds, the hand-back shape and three ways to start a member; B04 rewritten and one check added; every local check green |

## Log

- 2026-12-12 plan: `council-run-template` runs beside `profiles` though both
  regenerate `chat/bundle.md`, because the bundle is a byte-order concatenation
  and their hunks land far apart, so either merge order applies cleanly.
- 2026-12-12 plan: `moderator-skill` links the template only if it is on `main`
  when that piece starts, so it never ships a broken link.
- 2026-12-12 plan: the plan PR is not listed for merging until close-out; it
  carries the log.
- 2026-12-12 `profiles`: PR #41 opened, review approve; a separate
  `scripts/check-profiles.py` instead of extending check-council, no
  `.claude/agents/` links, profiles appended last in the chat bundle.
- 2026-12-12 `council-run-template`: PR #40 opened, review approve; a saved
  record goes to `council-runs/<slug>/<YYYY-MM-DD>.md`, like cook logs. A trial
  merge with #41 is clean and the bundle check passes after it.
- 2026-12-12 `moderator-skill`: may also touch `method/status-and-versions.md`,
  to add `council-runs/` to its layout list (a #40 review nit), and must say a
  single-context run has no rounds, so a one-context debate is not logged as
  single-context. It waits for the maintainer to merge #41.
- 2026-12-12 session 1 ends blocked on the maintainer's merges of #41 and #40.
- 2026-12-12 the maintainer merged #39, #41 and #40; #39 landed early, so the
  log and results continue on `piece/cos-2221-plan-closeout`, whose PR opens at
  close-out. Resumed for `moderator-skill` at his word.
- 2026-12-12 `moderator-skill`: PR #42 opened, review approve; B19 (no debate at
  the stove) added after B04, a one-context run is recorded as single-context
  with no rounds, the skill stays in one SKILL.md. Waits for the maintainer to
  merge #42; close-out follows.
- 2026-12-12 merges, all by the maintainer: #39 plan at 22:51:05Z (merge
  `43ebfd9`), #41 `profiles` at 22:51:08Z (`2e1a978`), #40
  `council-run-template` at 22:51:53Z (`920e506`), #42 `moderator-skill` at
  23:44:59Z (`47c5934`).
- 2026-12-12 CI: #39 and #41 were merged without `[skip ci]` in the merge
  commit, so one GitHub Actions run was queued on `main` and then cancelled,
  with no result; #40 and #42 were merged with `[skip ci]`, and no run started.
  Every piece landed on local checks.
- 2026-12-12 close-out: every piece landed, none parked. No lessons: nothing
  parked and nothing broke after landing. The plan's own PR #39 has no
  `Started:` line, so it has no row below. The plan is closed; this close-out
  PR is the maintainer's to merge.

## Results

Filled by the driver at close-out. Minutes run from the PR's `Started:` line to
its merge time; a parked piece gets `-`.

| Piece | PR | Start to merged (min) | Outcome |
| --- | --- | --- | --- |
| `profiles` | #41 | 27 | landed |
| `council-run-template` | #40 | 28 | landed |
| `moderator-skill` | #42 | 49 | landed |
