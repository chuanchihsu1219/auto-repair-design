# Case study: job-board monitor

**The first week showed that the agent was rarely the problem; the loop around it was, and fixing the loop turned escalations into automatic fixes.**

## The program

- Scans dozens of company career sites daily and emails a digest of new postings. Some sites are fetched over HTTP, others through a companion browser extension driving a real browser.
- Family: **Acquire (scraper)**, with a **Deliver** step (the daily email). Many independent targets, ground truth available (each site shows its own posting count).

## Before

- Each broken site meant opening a chat session, pasting logs, and approving a fix by hand.
- A first repair agent could only edit per-site adapters. When the root cause sat in shared code (a browser-tab pool after an extension release), 34 sites broke on the same morning and the agent could only watch.

## Design

- **Permissions by verifiability, not by folder.** Three questions decide auto-ship vs ask: is there an objective "fixed" check, can a wrong fix be detected and undone automatically, does it touch the owner's preferences.
- **Three code layers**:
  - Red lines (never auto-changed): bot-detection checks, domain allowlists and URL checks, login and cookies, rate limits, the deploy and repair code, and the tests that guard them (hashes frozen).
  - Shared mechanisms: changed only by a stricter repair tier that must turn a new reproduction test from red to green, pass the full suite, and pass a canary.
  - Per-site adapters: the ordinary tier.
  - Unlisted files are red lines.
- **Incident triage**: the same error across ≥3 sites and ≥2 site systems within 6 hours after a deploy becomes one incident, not 34 repairs.
- **Automatic rollback** of the browser extension when an incident matches its latest release.
- **Mail waits for repairs**: the digest is held up to 90 minutes so it reports fixed results, not breakage.

## Results (first 8 days, 2026-12-03 → 12-10)

| Outcome | Count |
|---|---|
| Repair cases opened | 60 |
| Fixed, shipped and confirmed by a post-ship recheck | 9 |
| Shipped then reverted automatically | 3 |
| Escalated to the owner | 19 |
| Recovered before a fix | 12 |
| Attempts that failed inside the loop | 17 |

Live numbers: [`results/RESULTS.md`](../../results/RESULTS.md).

## Lessons

- **Suspect the loop before the agent.** Ten consecutive failed repairs on one site were all loop defects: the agent could not see the real error, a sandboxed environment variable hid the browser's job queue, a cleanup test deleted a live worktree, a recheck counted failures from before the fix. Once fixed, the agent's first proposal (switch the site from HTTP to browser transport) was right.
- **Reproduce with current data.** Sample postings from the original failure had disappeared; reproduction now uses postings listed today.
- **Intermittent blocks are not closed by three clean probes.** A 403/429 share of 20% or more still counts as reproduced.
- **An owner's explicit retry is the retry.** Schedule limits apply to the loop, not to a direct request.
- **Keep every round's failure.** Storing only the last round hid why the first one failed.
