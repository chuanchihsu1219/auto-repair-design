# Auto-repair loop design: <project>

> Template: auto-repair-design v0.1 · Status: <draft | approved YYYY-MM-DD> · Owner: <name>

## Executive summary

**<One sentence: what the loop repairs on its own, what still reaches the owner, and the expected drop in the owner's interventions.>**

- **Autonomy level**: <0–3 and what it means here>.
- **Auto-ships**: <allowlist in one line>.
- **Never auto-changes**: <red lines in one line>.
- **Timing**: <when repairs run>.
- **Verification**: <gates + observation rule>.
- **Owner sees**: <notifications>.

## 1. Context

- **What the program does**: <one line>. Family: <acquire | transform | deliver | serve | platform>.
- **Facts confirmed by the owner**: <table from step 3>.
- **Failure profile (last 30 days)**: <counts by class; self-recovered; current handling>.
- **Variables**: <6 scores with one-line reasons>.

## 2. Owner's decisions

Verbatim answers to the trade-off questions, with date. Recommendations the owner accepted without change are marked "accepted default".

| Question | Owner's answer | Effect on the design |
|---|---|---|

## 3. Failure classes and triggers

| Class | Fingerprints today | Trigger | Loop behaviour |
|---|---|---|---|

## 4. Permissions

- **Agent call**: <flags, tools, budget, model, effort>.
- **Allowlist**: <paths and kinds of change>.
- **Red lines**: <paths and kinds of change>; unlisted files are red lines.
- **Owner-only actions**: <credentials, payments, …>.

## 5. Verification

- **Before shipping**: <scope check, reproduce, full tests, live probe, clean tree>.
- **After shipping**: <observation formula, clamp, "evidence insufficient" rule>.

## 6. Shipping, revert and limits

- **Ship path**: <commit | PR>. **Revert**: <rule>.
- **Limits**: <reverts per fingerprint, attempts per day, spend per attempt, concurrency>.
- **Pause switch**: <path>.

## 7. Architecture and adapter

| Capability | This project |
|---|---|
| Signal | |
| Evidence | |
| Test | |
| Probe | |
| Ship | |
| Revert | |

- **Process**: <entry point, schedule, lock, state file>.

## 8. Notifications

- Unchanged: <existing>. Added: shipped, reverted, needs approval, only-you.

## 9. Metrics

Incidents detected, confirmed fixes, reverts, escalations, self-recovered, unhandled internal errors (target 0), spend per confirmed fix.

## 10. Implementation brief

- Isolated worktree; merge only with all tests green; merge in a gap between scheduled runs.
- End-to-end rehearsal with one injected allowlisted fault.
- Not yet verified live: <list>.
