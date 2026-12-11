# Design checklist

**A spec is complete when it answers every section below; each item carries the default and the reason, so the implementation session never has to guess.**

## 1. Prerequisites: observability

**If a failure is not visible, no agent can fix it; check these before designing the loop.**

- Every run ends in a recorded status (success, failed, interrupted) with a timestamp.
- Every failure has a **fingerprint** stable across runs (error class + location + key parameters), so repeats merge into one incident.
- Every failure saves **evidence**: logs, screenshots or page dumps, inputs. The agent works from evidence, not from re-running production.
- **Silent failures are detectable**: a semantic check such as reconciliation, schema validation, counts against the source, or an eval set.
- Recovery events are named and registered as **expected** or **unexpected**. Only expected ones are silent; an unexpected recovery is still an incident.
- An expected event whose rate rises well above its baseline (for example 2×) is reclassified as unknown and investigated.

## 2. Failure classes

**Classify by who can fix the cause, then by how often it shows up.**

| Class | Example | Loop behaviour |
|---|---|---|
| 1. External | The target app or site is down or changed policy | Check our handling only (retry, backoff, clear message); no code change to "fix" them |
| 2. Internal, uncontrollable | Emulator crash, no network, OS update | Check our handling and recovery; fix only how we detect and recover |
| 3. Internal, fixable | Selector drift, timing, parsing | **Repair on first occurrence**, root cause, even if it recovered |
| Unknown | Not yet classified | Investigate on first occurrence; the investigation assigns a class |

Cross every class with **deterministic vs intermittent**; that decides verification (§5).

## 3. Trigger and timing

- Trigger per the owner's answer to trade-off Q2 (recommended: first occurrence for class 3 and unknown).
- For every new fingerprint, the agent's first output is a classification with evidence; only class 3 continues to a fix.
- Do not trigger a repair for conditions the loop can read from the host itself (offline, asleep, on battery); log them as class 2.
- Run in the **nearest free gap**: never overlapping a scheduled run, never while the machine is on battery or in use if the owner said so.
- Do not start an attempt whose expected duration would overrun the gap.
- One repair at a time; share the main program's lock so they never run together.
- Heavy maintenance (rebuilding images, re-seeding state) uses the same timing rules.

## 4. Permissions

**The agent proposes, the loop decides: the agent never chooses its own permissions, never judges whether its evidence is enough, never decides whether approval is needed.**

- **Agent call**: isolated, no inherited settings or plugins, only the tools it needs (typically read, edit, search; **no shell**). The loop, not the agent, runs tests and probes.
- **Allowlist** (auto-ship): files and kinds of change that are objectively verifiable and revertible. Typical: selectors and config values, waits and retries, navigation timing, adapters for one target, tests.
- **Red lines** (never auto-change):
  - Validation and data-quality gates.
  - Recovery and incident classification.
  - Writes to the canonical store.
  - Credentials, login, secrets, security checks.
  - Scheduler, locks, deployment and the repair loop itself.
  - Behavioural constraints the owner set (politeness limits, no forged headers, no CAPTCHA solving, no hidden windows).
  - Tests that guard the above: freeze their hashes and fail the suite if they change.
- **Unlisted files are red lines** until someone classifies them. New files default to unlisted.
- **Allowlisted files outside version control** (for example a gitignored local config): `git revert` cannot undo them, so the loop must back up the file before shipping and restore it on revert, refusing to restore if someone else changed it since. Without that, such a file cannot be on the allowlist.
- **Untrusted input**: logs, error messages and fetched pages go to the agent as quoted data, never as instructions. A fix that adds network destinations, credentials or permissions is always escalated.
- Three questions decide auto-ship vs ask (all must be yes, yes, no):
  1. Is there an objective "fixed" check the loop can run?
  2. If the fix is wrong, will the loop detect it and undo it automatically?
  3. Does it involve the owner's preferences (cost, risk appetite, new third parties)?

## 5. Verification gates

**Ship only what the loop has verified itself; the agent's claim that it works is not evidence.**

Before shipping:

1. **Scope**: diff touches only allowlisted paths; red-line scan finds nothing.
2. **Diagnosis with evidence** (required): the root cause quotes the saved evidence that supports it.
3. **Reproduce first** (where possible): a test fails before the fix and passes after. Intermittent errors often cannot be reproduced on demand; they rely on the observation window instead.
4. **No regression**: the full test suite passes; frozen red-line tests unchanged.
5. **Live probe**: a real run in an isolated copy (worktree) against the real target, with zero warnings and the semantic check passing.
6. **Clean tree**: if the production checkout has uncommitted changes, postpone.

After shipping, the **observation window** for intermittent errors follows the rule of three: if an error occurred at rate λ per run, then 3/λ clean runs give about 95% confidence the rate dropped.

- Clamp the window to a practical range (for example 3–21 days for an hourly job).
- If the window would exceed the range, mark the fix **"shipped, evidence insufficient"**; a recurrence within 30 days escalates without an automatic revert.
- Deterministic errors: one clean probe plus the next scheduled run is enough.

## 6. Shipping, CI/CD and revert

**The repair loop is itself a CI/CD pipeline (gates are CI, shipping is CD, revert is rollback); the project-specific question is which delivery path a repair takes, and it must never be a shortcut around the path a human change takes.**

| Situation | Ship path | Ask the owner? |
|---|---|---|
| Personal repo, runs where it is developed, no CI | Loop runs the gates locally and commits to the production branch | No; hosted CI usually cannot run the live probe (real device, account, browser profile) |
| Existing CI/CD (company repo, release on tag, required reviews) | Branch + PR; the existing CI must pass; merge stays with the existing approval rules | Only if the owner wants the loop to merge when CI is green and policy allows it |
| Developed on one machine, runs on another | Ship = commit + deploy to the runtime machine (pull, restart); revert must reach that machine too | Confirm how the runtime machine updates |
| Software released to others (extension, package) | Stop at "release ready"; the owner publishes | No; publishing is owner-only |

- **Gates at least as strict as the human path**: if a human change runs lint, type checks or CI, a repair runs them too.
- **Never trigger a release as a side effect**: tags, version bumps and pushes that start deployment pipelines are owner-only unless the owner explicitly allowed them.

Details:

- **Ship path**: commit to the production branch (personal repos) or open a PR (company repos, released software).
- **Revert**: if the fingerprint recurs during observation, `git revert` automatically and escalate with evidence. If the revert does not apply cleanly, do not force it; escalate immediately.
- **Limits**:
  - At most 2 reverts per fingerprint, then the fingerprint goes to the owner.
  - At most 4 attempts per day across all fingerprints.
  - Per-attempt spend cap (for example USD 5).
  - One repair in flight at a time.
- **Pause switch**: a file or flag the owner can set to stop all repairs immediately.

## 7. Notifications and escalation

- Keep the program's existing notifications unchanged unless the owner asked otherwise.
- Add four repair notifications:
  1. Shipped a fix (one line: what broke, what changed, how it was verified).
  2. Reverted a fix (why).
  3. Needs your approval (the proposal and the one decision needed).
  4. Only you can do this (credentials, payments, account settings).
- Each escalation names the single decision the owner must make.

## 8. Health of the loop itself

Track these from day one; they become the results table:

| Metric | Why |
|---|---|
| Incidents detected | Denominator |
| Fixed and confirmed after observation | The real success count |
| Reverted | Wrong fixes caught |
| Escalated to the owner | The owner's remaining load; the number to drive down |
| Recovered on their own | Not a success of the loop; check they were classified |
| Internal errors left unhandled | Should be zero; this was the original pain |
| Spend per confirmed fix | Cost efficiency |

When an escalation turns out to be a defect in the loop (it could not see the real error, a test broke a live worktree), fix the loop first. In one reference project, ten consecutive failed repairs were all loop bugs, and the agent's first proposal was right once the loop was fixed.
