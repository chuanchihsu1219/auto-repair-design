# auto-repair-design

**Make the scripts you run unattended repair themselves, safely, without you approving every fix.**

A Claude Code skill that designs an agent auto-repair loop for your project in one conversation. It asks only the questions only you can answer, then writes a design spec and a `REPAIR.md` that a coding agent can implement.

[繁體中文](README.zh-TW.md) · [Results](results/RESULTS.md) · [Case studies](docs/case-studies/)

---

## Why

If you run scrapers, app or browser automations, data pipelines or scheduled reports, you know the cycle:

1. **It breaks, and you have to start a session to fix it.** Every time.
2. **The agent keeps asking "should I fix this?"** The answer is always yes.
3. **Fixes stay shallow.** "It usually recovers" errors are never root-caused, and some problems are never handled at all.

An auto-repair loop removes all three, but only if it is designed carefully: what may ship without you, how a fix is proven, how a wrong fix is undone. That design is where most of the risk is, and it is what this skill does.

## What you get

In about 20 minutes, in your own repository:

| File | What it is |
|---|---|
| `docs/auto-repair-loop-design.md` | A complete spec: failure classes, triggers, the agent's permissions, verification gates, observation windows, revert rules, limits, notifications, architecture |
| `REPAIR.md` | A short public declaration of what your program repairs on its own and what always goes to a human |
| An implementation brief | Ready for a separate coding session to build the loop from the spec |

## Quick start

**1. Install** (in Claude Code):

```
/plugin marketplace add chuanchihsu1219/auto-repair-design
/plugin install auto-repair-design@auto-repair-design
```

Or copy `skills/auto-repair-design/` into `~/.claude/skills/` (all projects) or `.claude/skills/` (one project).

**2. Run it in your project:**

```
/auto-repair-design:auto-repair-design
```

Or just say *"design an auto-repair loop for this project"*.

**3. Answer the trade-off questions**, review the spec, and let a coding session implement it.

**Optional:** put your standing answers in `skills/auto-repair-design/local/preferences.md` (gitignored; see the example) and the skill will stop asking them.

## How it works

**The skill asks about your preferences, not about facts, because a sensible default can be exactly backwards for you.**

| Step | What happens | You |
|---|---|---|
| 1. Read the project | Code, logs, failure history, existing retries | — |
| 2. Classify | One of five families; six variables scored | — |
| 3. Confirm facts | Inferred facts shown with evidence | One glance |
| 4. Trade-offs | 11 core questions + project-specific ones, each with a default | **The main part** |
| 5. Full design | Key decisions to confirm; the rest recommended | One "accept all" list |
| 6. Architecture | Template flow + your project's adapter | Confirm the adapter |
| 7. Deliver | Spec, `REPAIR.md`, implementation brief | Start the build |

The trade-off questions came from a real review in which four reasonable defaults were all wrong for the owner: repair overnight (they wanted the nearest gap), wait for three occurrences (they wanted the first), ignore errors that self-recover (they wanted every one root-caused), cut notifications (they were fine). [See the questions.](skills/auto-repair-design/references/tradeoff-questions.md)

## Design principles

- **The agent proposes, the loop decides.** The agent never chooses its own permissions, judges its own evidence or decides whether it needs approval. It gets read and edit tools, no shell.
- **Auto-ship only what is verifiable and reversible.** Three questions: is there an objective "fixed" check, will a wrong fix be detected and undone automatically, does it touch your preferences.
- **Unlisted files are red lines.** Validation, credentials, data writes, the scheduler and the repair loop itself are never auto-changed.
- **Prove intermittent fixes statistically.** Observation windows follow the rule of three; recurrence triggers an automatic revert.
- **No shortcut around your delivery path.** If your changes go through CI and review, so do the repairs.
- **Self-contained per project.** A template, not a shared dependency; the repair loop runs as its own process so a broken program cannot take its repairer down.

[Best practices and sources](skills/auto-repair-design/references/best-practices.md)

## Does it fit my program?

| Family | Examples | Default starting point |
|---|---|---|
| **Acquire** | Scrapers, API collectors, app or browser automation | Auto-ship allowlisted fixes with auto-revert |
| **Transform** | ETL, data pipelines, LLM pipelines | Fix on a branch; auto-ship only behind an eval set |
| **Deliver** | Reports, notifications, syncs, released software | The loop prepares, you release |
| **Serve** | Internal tools and services people use | Canary first, then roll out |
| **Platform** | Local maintenance scripts | Allowlisted config only |

If failures in your program are not recorded yet, the skill's first deliverable is observability, not a repair loop.

## Results

**Two of the author's own projects run loops designed this way; the interesting part is not the count but what the loop handled without asking and where it rightly stopped.**

From the first week of the job-board monitor:

- **Fixed without asking**: 19 Taiwan postings were being silently dropped because one site spelled two place names in ways the filter did not know (one was a typo). The loop found it, added both spellings, and proved the count now matches the site's own.
- **Caught its own mistake**: a fix passed every gate but failed the post-ship recheck. The loop reverted it, and the next attempt added the missing test and was confirmed.
- **Stopped at the boundary**: a site that looked rate-limited was left alone, because working around blocks is a red line. The owner got one question instead of a silent workaround.

The table below is regenerated from the projects' repair records; only aggregate counts are published.

<!-- results:start -->
| Project | Family | Since | Cases | Confirmed fixes | Auto-reverted | Escalated to owner |
|---|---|---|---|---|---|---|
| [Job-board monitor](docs/case-studies/job-board-monitor.md) | Acquire (scraper) | 2026-12-03 | 60 | 9 | 3 | 19 |
| [Utility-app collector](docs/case-studies/utility-app-collector.md) | Acquire (app automation) | 2026-12-11 | — | — | — | — |
<!-- results:end -->

An honest note: most failed attempts in that first week were defects in the loop, not the agent. Ten consecutive failed repairs on one site were loop bugs, and the agent's first proposal was right once they were fixed. [All cases and numbers](results/RESULTS.md)

## Repository layout

```
.claude-plugin/           plugin and marketplace manifests
skills/auto-repair-design/
  SKILL.md                the workflow
  references/             trade-off questions, families, checklist, architecture, sources
  templates/              design-spec.md, REPAIR.md
  local/                  your personal defaults (gitignored)
docs/case-studies/        two real implementations
results/RESULTS.md        live numbers
scripts/collect_results.py  regenerates the results from private records
```

## Use it, then tell us

- **Add a `REPAIR.md` to your repo** and link back here, so others can see what your program fixes on its own.
- **Open an issue with your case**: the program family, the trade-offs you chose, what broke the loop. Real cases are how the questions and defaults improve.
- **Contribute a collector** to `scripts/collect_results.py` if you want your results in the table.

## Security

Review a skill before you install it. The skill itself is Markdown only. The `scripts/` folder holds the author's results tooling (two Python scripts and a PowerShell privacy scan) that reads only local files you point it at; nothing here installs hooks or MCP servers. The loops it designs run an agent on your machine, which is why permissions and red lines are the core of every spec.

## License

MIT
