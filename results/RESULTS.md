# Results

**The loops fix the problems the owner used to be asked about, catch their own wrong fixes, and stop where a human decision is really needed; the numbers show how often, the cases below show what that looks like.**

Every case below used to mean a chat session, pasted logs and a "should I fix this?" question. Site and company names are removed; the facts are from the loops' own repair records.

## Numbers

<!-- numbers:start -->
Counts as of 2026-12-11.

| Project | Family | Records | Detected | Confirmed | Shipped, observing | Reverted | Escalated | Self-recovered | Failed attempts | Open |
|---|---|---|---|---|---|---|---|---|---|---|
| Job-board monitor | Acquire (scraper) | 2026-12-03 → 2026-12-10 | 60 | 9 | 0 | 3 | 19 | 12 | 17 | 0 |
| Utility-app collector | Acquire (app automation) | — → — | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
<!-- numbers:end -->

- **Confirmed**: shipped automatically and passed the post-ship check.
- **Escalated**: reached the owner (approval, or something only a human can do). The design drives this number down, but never to zero by crossing a red line.
- **Self-recovered**: the failure went away before a fix. Counted, not claimed as a success.
- **Failed attempts**: the loop could not finish an attempt. In the first week these were mostly defects in the loop itself (see the [case study](../docs/case-studies/job-board-monitor.md#lessons)).

## December 2026: job-board monitor

### Fixed without asking

These are fixes the owner would always have approved and had no time to investigate.

| What broke | What the loop did | How it was verified |
|---|---|---|
| A site wrote one Taiwan district in an unusual romanisation and misspelled a city name. 19 Taiwan postings were silently filtered out as "overseas". | Added both spellings to that site's own accept list, leaving the shared list untouched, plus a fixture test for both forms. | Dry run matched the count the site itself shows. |
| Six internship postings had no location field. The place appeared only as a suffix of the job title. | Taught the engine to fall back to the title suffix and expand it with the site's own location codes. | List grew from 526 to 532; new unit test. |
| A site labelled 13 postings with a regional shorthand covering Taipei and New Taipei. | Added the shorthand to that site's accept list; tests check overseas and other-country postings are still dropped. | Dry run plus post-ship recheck. |
| A site's search pages started redirecting to a new domain, so the browser fetch left the allowed host. The JSON endpoint on the original host still worked. | Switched that site to the same-host JSON endpoint. No new domain was added. | Full suite green; post-ship recheck passed. |

### Caught its own mistake

| What happened | What the loop did |
|---|---|
| A site's only Taiwan posting closed, so the country filter disappeared and the reader reported "incomplete" forever. The first fix passed its gates but failed the post-ship recheck. | Reverted it automatically. The next attempt pinned the global country ID and added a test where an empty, complete list is valid; it was confirmed. |
| A fix was reverted because the recheck counted failures recorded before the fix shipped. | The false revert exposed a loop defect; the recheck now counts only runs after shipping. |

### Stopped at the boundary

These went to the owner on purpose. Each one would have needed a red line crossed or a preference only the owner can set.

| What the agent found | Why it stopped |
|---|---|
| A site's job API kept failing, even in a real browser, in a way consistent with rate limiting. | Working around rate limits or blocks is a red line. No change; the owner was asked to check the site by hand. |
| A board went from about 110 postings to 0; the company had moved its postings to its own domain. | A new source and a new network destination are the owner's decision. |
| A site started showing a challenge page; reading it would need a domain added to the browser fetch list. | Any new network destination is escalated, never added by the agent. |
| A "missed posting" alert was a genuine Hong Kong job. | Not a bug: the agent refused to widen the Taiwan filter and added a test proving the job is correctly excluded. |

## How this page is updated

- **Numbers** are regenerated from the private records by `scripts/collect_results.py`.
- **Cases** are drafted every two weeks from `scripts/export_cases.py` output, anonymised, and published only after the owner reviews them.
