# Results update every two weeks (instructions for the drafting session)

**Draft the latest results for the owner to review; never commit to `main` or push without the owner's approval in chat.**

Reply to the owner in Traditional Chinese (Taiwan). Write the drafts in English.

## Steps

0. Work in this repository's folder. If the working tree has uncommitted changes, notify the owner and stop. Otherwise create a branch: `git switch -c results/YYYY-MM-DD`.
1. Run `python scripts/collect_results.py` (numbers in `results/RESULTS.md` and both READMEs).
2. Read the date in `results/.drafts/last-edition.txt` (if missing, use 14 days ago), run `python scripts/export_cases.py --since <that date>` and read the newest `results/.drafts/cases-*.json`. If there are no new cases and the numbers did not change, notify the owner in one line and stop.
3. Pick 3–6 cases that best show qualitative value, across three buckets:
   - **Fixed without asking**: a real problem the owner would otherwise have been asked about. Prefer silent data loss, root causes in shared code, and fixes that needed real investigation.
   - **Caught its own mistake**: a revert, and what the loop learned from it.
   - **Stopped at the boundary**: an escalation that was right, naming the red line or the owner preference that stopped it.
   - Skip escalations caused by loop defects unless the defect is itself instructive; say so if you include one.
4. Add the cases under `## <Month YYYY>: <project>` (create the section if this month has none; append to it otherwise) to `results/RESULTS.md` above "How this page is updated", in the same table format as earlier months.
5. If a case study's "Lessons" or "Status" is out of date, draft the change there too.
6. **Anonymise**: no company, site, product or person names; no addresses, account names, URLs or hostnames from the private projects. Describe sites by what matters ("a site's search pages started redirecting to a new domain").
7. Run `scripts/privacy-scan.ps1` and fix every hit.
8. Commit on the branch with explicit paths, then switch back to `main`. Do not merge or push.
9. Notify the owner: the cases you picked (one line each), the branch name, and one question: publish (merge to `main` and push) or revise.

## Publishing (only after the owner says yes in chat)

- Run the privacy scan again, merge the branch into `main` and push.
- Write today's date to `results/.drafts/last-edition.txt`.
