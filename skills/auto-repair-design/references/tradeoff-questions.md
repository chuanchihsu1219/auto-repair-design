# Trade-off questions

**Ask about preferences, not facts: the questions worth the owner's time are the ones where a reasonable default can be exactly backwards for them.**

## 1. Why these questions

In the project this skill came from, four defaults were wrong in one design review. Each looked sensible and each was the opposite of what that owner wanted. The defaults below are general starting points, not that owner's answers; another owner may choose the other end on any of them:

| Conflict | The "sensible" default | What the owner wanted | The trade-off underneath |
|---|---|---|---|
| Repair timing | Repair overnight to keep the machine free during the day | Repair in the nearest free gap | Recovery speed vs resource use |
| Trigger threshold | Wait for 3 occurrences | Investigate on the first | Fix early vs occasionally investigate noise |
| Intermittent errors | Ignore errors that recover on their own | Root-cause every internal error | Less work vs thoroughness |
| Notifications | Reduce them, they must be noisy | They are fine as they are | Quiet vs transparent |

Facts (who uses the output, where it runs) can be inferred and confirmed in one glance. Preferences cannot.

## 2. The 11 core questions

For each: the default, why, and what flips if the owner chooses the other end. Adjust the default by the program family (`categories.md`) before asking.

| # | Question | Default | Why the default | If the owner picks the other end |
|---|---|---|---|---|
| 1 | **When should a repair run?** Nearest free gap / a fixed quiet window (e.g. night) | Nearest free gap that does not overlap a scheduled run | A night-only repair turns one bad run into a lost day | Fewer interruptions of the machine; recovery waits up to a day |
| 2 | **When does an error trigger a repair?** First occurrence / after N occurrences | First occurrence for fixable and unknown classes | Waiting for N lets data gaps pile up, and intermittent errors may never reach N | Fewer wasted investigations; slower and rarer fixes |
| 3 | **Chase intermittent errors that recover on their own?** Ask separately for (a) fixable and unknown classes, (b) internal but uncontrollable (emulator, network, OS) | (a) Yes, root-cause them. (b) Only check our detection and recovery | "It recovers" hides a defect that costs data every time; uncontrollable causes cannot be fixed in our code | Less agent spend; recurring gaps accepted |
| 4 | **Notification volume?** Keep current / reduce / add more | Keep current, add only repair outcomes | Owners rarely find well-labelled alerts noisy; silence hides drift | Fewer pings; the owner learns about problems later |
| 5 | **Missing value vs suspicious value?** Prefer a gap / prefer a value flagged later | Prefer a gap | A wrong number pollutes everything downstream and is hard to find | Fuller datasets; needs a later audit of flagged values |
| 6 | **On failure: stop or degrade?** Stop and wait for a fix / keep going with stale or partial output | Stop for data producers, degrade for services people use | Producers can backfill; users need something now | Different blast radius; the spec must say what "degraded" outputs look like |
| 7 | **Thin evidence?** Do not ship / ship and rely on auto-revert | Do not auto-ship; propose for approval | Revert only catches what the checks can see | Faster fixes, more reverts, some silent misses |
| 8 | **Size of change?** Minimal patch only / allow refactors | Minimal patch | Small diffs are easier to verify and revert | Healthier code over time; harder verification |
| 9 | **Spend?** Hard monthly cap / no cap while fixing | Per-attempt and per-day caps, no monthly cap | A per-attempt cap stops runaway loops; a monthly cap can block an urgent fix | Predictable bill; fixes may wait for next month |
| 10 | **Push after an automatic commit?** Commit locally only / push to the remote | Ask only if a remote exists; default commit locally only | A push can trigger CI, deploys or publish the change; local commits stay reversible in private | Off-machine backup and visibility; pushes may start pipelines |
| 11 | **How do you want to be involved?** Results only / see every change | Results only, with a one-line summary per shipped fix | Reviewing every change is the work the loop is meant to remove | More detailed reports; more of the owner's time |

## 3. Finding project-specific questions

**After the core ten, look for trade-offs that only this project has; there are usually one to three.**

Look for these signals in step 1:

- **A free gap that may be too short**: ask whether a repair that would overrun the gap may start at all (default: no).
- **Two outputs of different value**: daily total vs hourly series, list page vs detail page. Ask which one a fix may sacrifice.
- **A resource shared with a person**: a desktop the owner also uses, a browser profile, a phone. Ask when the loop may take it.
- **A third party that can notice**: rate limits, account bans, polite scraping rules. Ask how much risk of being blocked is acceptable for a faster fix.
- **Many independent targets**: dozens of sites or tenants. Ask whether a fix may roll out to one target first.
- **An irreversible side effect**: emails, posts, payments, deletes. Ask whether any repair may touch that path at all.
- **A cost that grows with retries**: paid APIs, metered model calls. Ask for the ceiling.
- **Legal or contractual limits**: terms of service, company policy, data residency. Do not ask; state them as red lines.

## 4. How to ask

- Ask at most four questions at a time, most consequential first.
- Put the default first and label it as recommended; give a one-line reason.
- Offer "keep the default for all remaining questions" so the owner can stop early.
- Record answers verbatim in the spec under "Owner's decisions", separate from your recommendations.
