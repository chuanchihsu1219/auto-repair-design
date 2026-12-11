---
name: auto-repair-design
description: Design an agent-driven auto-repair loop for a program that runs unattended (scraper, app or browser automation, ETL or data pipeline, report or notification generator, sync job, internal service, local maintenance script, LLM pipeline). It first pins down how much autonomy the owner wants and which trade-offs they care about, then recommends a complete design (autonomy level, auto-ship allowlist and red lines, verification, repair timing, observation window, auto-revert, limits, notifications, architecture) and writes a design spec plus a REPAIR.md that declares the repair scope. Implementation happens in a separate session. Use when the user says "auto-repair", "self-healing", "fix itself", "auto-remediation", "repair loop", "I'm tired of opening a session every time it breaks", "自動修復", "讓它自己修", or asks why something was not auto-fixed or how to scope a repair agent's permissions.
---

# Auto-repair design

**This skill produces two files for the target project: a design spec that an implementation session can follow, and a `REPAIR.md` that tells anyone what the program repairs on its own. It does not write the repair loop itself.**

- **Why no code**: there is no community-standard codebase for repair loops around small scheduled programs (`references/best-practices.md` §8), and asking a coding agent to implement a clear spec is cheap. A wrong spec is the expensive part.
- **The pains this design exists to remove** (check every design against them):
  1. Each fix needs a new chat session that the owner has to start.
  2. The owner keeps being asked "should I fix this, and how?" when the answer is always "yes, obviously".
  3. Fixes are shallow: intermittent errors are skipped because "it usually recovers", and some problems are never handled.
- **Goal**: within safe limits, minimise how often the owner has to step in. A change the owner would always approve, and has no time to review, should ship without them.

## Personal defaults

If `local/preferences.md` exists next to this file, read it first. It holds the owner's standing answers (language, document style, trade-off defaults, model and data-boundary rules). Use them as defaults in steps 3–5 and say which ones you applied. The folder is gitignored; `local/preferences.example.md` shows the format.

Reply in the user's language. Write the spec in the target project's documentation language.

## Workflow

| Step | What happens | Ask the owner? |
|---|---|---|
| 1. Read the project | Code, logs, failure history, existing recovery | No |
| 2. Classify | Place it in one of 5 families; score 6 variables | No |
| 3. Confirm facts | Show inferred facts with evidence | Round 1 |
| 4. Trade-offs | 11 core questions plus project-specific ones, each with a default | **Round 1 (doubtful ones), round 2 (the rest)** |
| 5. Full design | Derive everything else from the answers | Round 2 |
| 6. Architecture | 8-stage template, adapter, separate process | Round 2 |
| 7. Deliver | Spec, `REPAIR.md`, implementation session | Confirm before starting it |

### Step 1: Read the project (do not ask)

**Find out everything you can yourself, so the owner only answers what only they can answer.**

- Read the README, architecture docs, scheduler config and entry points.
- Find failure evidence: logs, incident tables, notification history, `fix:` commits.
- **With history**: count the last 30 days by error class: how often, whether it recovered on its own, how long recovery took, how it is handled today.
- **Without history**: infer failure modes from the code and make "add observability" the first deliverable (step 5, prerequisites).
- Note any existing retries, recovery events or alerts. The design builds on them.

### Step 2: Classify (do not ask)

**Place the program by where it sits in the data flow; when it spans families, the riskiest one wins.**

- Families, program types and their defaults: `references/categories.md`.
- Score the 6 variables (deterministic or intermittent, loud or silent, reversible, verifiable in isolation, ground truth available, runtime and cadence), defined in the same file.
- The result sets the defaults for step 4 and the starting autonomy level for step 5.

### Step 3: Confirm facts (one confirmation)

**Infer the facts, show them with evidence, and let the owner correct only what is wrong.**

| Fact | Inferred | Evidence |
|---|---|---|
| Who uses the output | e.g. only the owner | e.g. writes to a personal folder |
| Data sensitivity | e.g. personal credentials | e.g. `.env` holds a login |
| Who may change the code | e.g. personal repo, direct push to `main` | e.g. remote is a personal GitHub |
| Where and when it runs | e.g. laptop, hourly | e.g. Task Scheduler entry |
| Existing CI/CD and release path | e.g. none; or PR + required CI; or release on tag | e.g. `.github/workflows/`, branch protection, deploy scripts |
| Failure profile | e.g. 71 incidents in 30 days, 59 recovered within 3 h | e.g. incident table |

- **State the compliance boundary**: confidential or customer data must not be sent to a model account that is not approved for it. Company repos usually forbid unreviewed merges, which caps autonomy at "fix on a branch and open a PR".

### Step 4: Trade-off questions (the main part)

**Spend the owner's time on trade-offs where a sensible default may be the opposite of what they want; questions and defaults are in `references/tradeoff-questions.md`.**

- **11 core questions**: repair timing, trigger threshold, whether to chase intermittent errors (fixable vs uncontrollable asked separately), notification volume, completeness vs correctness, stop vs degrade, acting on thin evidence, size of change, spend, push after commit, how the owner wants to be involved.
- **Keep the owner's load to two rounds at most** (the goal is less intervention, including during design):
  - Round 1: the step-3 facts plus the 2–4 trade-offs where project evidence makes the default doubtful.
  - Round 2: one list of every remaining default and the step-5 recommendations, with "accept all" as the first option.
  - Skip a question entirely when project evidence already answers it (for example, a reverted commit that cut notifications shows the owner wants them), and say what evidence you used.
- **Project-specific questions**: derive them from step 1 (method in §3 of that file). Example: "is the daily total or the hourly series more important?"
- **Each question carries** a default, the reason, and what changes if the owner picks the other end.
- Ask at most 4 at a time, most important first, with your structured-question tool if you have one. Record the answers verbatim and mark them as the owner's words.

### Step 5: Full design

**Derive the full design from the answers in three tiers: confirm key decisions, recommend low-priority values for one-click acceptance, and settle implementation details without asking.**

| Tier | Covers | How |
|---|---|---|
| Key (confirm) | Autonomy level, auto-ship allowlist, red lines, owner-only actions (anything not already settled in step 4) | List each with its reason; confirm in round 2 |
| Low priority (recommend) | Observation formula, limit values, new notification types, revert conditions | One list, one "accept all" option |
| Details (don't ask) | Agent CLI flags, state file format, retry spacing, locking | Write into the spec |

Everything the design must cover, with the reasoning, is in `references/design-checklist.md`:

- **Prerequisites**: failures are visible, silent failures are detectable, each failure has a fingerprint and saved evidence. If not, fix that before adding an agent.
- **Failure classes**: external, internal but uncontrollable, internal and fixable, unknown; crossed with deterministic vs intermittent.
- **Permissions**: allowlist, red lines, unlisted files are red lines; decisions separate from execution; external content is untrusted input.
- **Verification**: ship gates; observation windows for intermittent errors by the rule of three.
- **Shipping, CI/CD and revert**: which delivery path a repair takes (local gates and commit, PR through existing CI, deploy to a runtime machine, or stop at release-ready), automatic revert, limits. A repair never takes a shortcut around the path a human change takes.
- **Notifications and escalation.**

### Step 6: Architecture

**Each project stays self-contained with no shared runtime dependency: the common flow comes from a template, project differences live in an adapter, and the repair loop runs as its own process.**

- The 8-stage template, the 6 adapter capabilities and how to run the loop separately: `references/architecture.md`.
- Include the adapter in round 2 for confirmation, e.g. "verification boots the Android emulator" or "verification drives Chrome"; do not open a separate round for it.
- Two reference implementations are summarised in the repository's `docs/case-studies/`.

### Step 7: Deliver

**The deliverables live in the target project and an implementation session builds from them; this skill stops at the spec.**

1. **Design spec** in the project's `docs/`, from `templates/design-spec.md`. Follow the project's naming convention; otherwise use `auto-repair-loop-design.md`.
2. **`REPAIR.md`** at the project root, from `templates/REPAIR.md`. It declares what is repaired automatically and what always goes to a human, and doubles as the feature description when the project is published.
3. **Self-review**: conclusion first in every section, one-sentence headlines, short bullets, no unexplained internal names.
4. **Commit the spec** with explicit paths, following the project's git rules.
5. **Start the implementation in a separate session** (if your environment can start one; otherwise hand the owner a ready-to-paste brief). The brief points at the spec and requires:
   - Develop in an isolated worktree; merge into the production branch only when all tests pass.
   - If a scheduler runs from the production branch, merge in a gap between runs.
   - Finish with an end-to-end rehearsal: inject one allowlisted fault and watch the loop fix it and notify.
6. **Track results**: once the loop is live, register the project with the results collector if the owner keeps one (this repository ships `scripts/collect_results.py`).

## Red lines for this skill

- **Do not answer trade-off questions for the owner.** Offer defaults; only confirmed answers go into the spec.
- **Do not present your suggestions as the owner's intent.** The spec marks "owner's words" and "recommendation" separately.
- **Do not skip observability.** If failures are not visible, the first deliverable is logging and fingerprints, not a repair loop.
- **Never design a loop that can edit its own safeguards.** The loop's code, the verification gates and the red-line list are always red lines.
