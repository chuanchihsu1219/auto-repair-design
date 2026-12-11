# Case study: utility-app collector

**This is where the skill came from: four "sensible" defaults turned out to be the opposite of what the owner wanted, so the skill now asks about trade-offs before it designs anything.**

## The program

- Records home electricity usage every hour by driving a building's tenant app (Android) inside a headless emulator on a laptop, then writes a local database and a spreadsheet.
- Family: **Acquire (app automation)**. Highly intermittent failures (emulator, network, app updates); verification needs the real emulator and the real account; ground truth available (the daily total must reconcile with the hourly series).
- Data rule set by the owner: a missing hour is better than a fake zero.

## Before

- 71 incidents in 30 days, every one notified; 59 recovered on their own within 3 hours.
- Recurring classes that "recovered" were never root-caused: app-update prompts after a stale emulator snapshot, a cost card lagging the kWh card during usage spikes, selector drift, data-screen timeouts.
- Each fix needed a new chat session started by the owner.

## The design review

The owner's intent, in their words: they want the collector to run with no maintenance effort, and changes they would always approve and have no time to study should not need them.

| Topic | First proposal | Owner's decision |
|---|---|---|
| Repair timing | Overnight | Nearest free gap between hourly runs (minutes 10–45, on AC power) |
| Trigger | After 3 occurrences | First occurrence, for internal fixable and unknown errors |
| Intermittent errors | Skip if they self-recover | Root-cause every internal error |
| Notifications | Reduce | Keep as is, add four repair outcomes |
| Observation period | — | Delegated: rule of three, 3–21 days |

## Design

- **Classes**: external (check handling only), internal uncontrollable (check handling only), internal fixable (repair on first occurrence), unknown (investigate).
- **Allowlist**: UI selectors in config, waits, retries and navigation timing, tests.
- **Red lines**: validation, recovery classification, database writes, credentials and login, the scheduler, lock and the repair loop.
- **Gates**: full test suite plus a live probe in a worktree with zero warnings; commit to local `main`; postpone if the tree is dirty.
- **Limits**: 2 reverts per fingerprint, 4 attempts per day, USD 5 per attempt, one at a time.
- **Separate process** sharing the collector's lock; state in its own file, never the collector's database.

## Status

- Two root-cause fixes shipped by hand during the review (in-run resample for the lagging cost card; automatic snapshot rebuild after app updates).
- The repair loop was implemented on 2026-12-11 in an isolated worktree; results will appear in [`results/RESULTS.md`](../../results/RESULTS.md) once it is live.
