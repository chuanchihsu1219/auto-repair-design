# Program families and variables

**Most differences between programs reduce to two things, what a wrong fix costs and how hard it is to prove a fix works; the families give defaults and the variables adjust them.**

## 1. Five families by position in the data flow

Classify by where the program sits: it **acquires** data, **transforms** it, **delivers** results, **serves** people, or maintains the **platform** it runs on. Each family has one dominant risk. A program that spans families takes the strictest defaults among them (a collector that also emails a report is acquire + deliver).

| Family | Program types | Dominant risk | Strictest default gate | Starting autonomy |
|---|---|---|---|---|
| **Acquire**: pull data from outside | Scrapers and API collectors; app or browser automation | The other side changes; extraction silently returns wrong values | Reconcile against a number the source itself shows | Auto-ship + auto-revert for allowlisted files |
| **Transform**: convert or judge data | ETL and data pipelines; LLM and AI pipelines | Silent miscalculation contaminates everything downstream | Golden sample or eval set must match before and after | Fix on a branch; auto-ship only with an eval gate |
| **Deliver**: send results out | Reports and notifications; sync and integrations; software released to others | Once sent, it cannot be recalled | Owner releases; the loop prepares the fix | Fix on a branch, owner approves |
| **Serve**: people use it now | Long-running services and internal tools | A bad fix hurts users immediately | Canary on a slice, then full rollout | Auto-ship behind canary + auto-revert |
| **Platform**: maintain the machine | Local maintenance scripts (time sync, backups, updaters) | A bad fix can break the machine itself | Change only allowlisted config values | Allowlisted config only |

### Type notes

| Type | Example | What is special |
|---|---|---|
| Scraper or API collector | Job-board monitor | Many independent targets: fix one, watch, then roll out |
| App or browser automation | Utility-app collector on an emulator | Verification needs the real device and account; many intermittent errors |
| ETL or data pipeline | Warehouse loads | Writes are hard to undo; often a company repo with mandatory review |
| LLM or AI pipeline | Classification, summarisation | Failure is lower quality, not a crash; needs an eval set |
| Report or notification | Weekly digest | Quality issues outnumber crashes; sending is irreversible |
| Sync or integration | Calendar or chat sync, webhooks | Writes into someone else's system, often as the owner |
| Released software | Browser extension, shared skill | Cannot be recalled instantly; stop at "ready to publish" |
| Service or internal tool | Team portal | Live users; needs canary and fast revert |
| Local maintenance script | Clock sync, auto-update | Runs with machine privileges; tightest allowlist |

## 2. Six variables

Score each before choosing defaults. The first column decides verification, the next two decide how much autonomy is safe.

| Variable | One end | Other end | What it changes |
|---|---|---|---|
| **1. Deterministic or intermittent** | Reproduces every time | Appears in some runs only | One reproduction proves a fix vs a statistical observation window |
| **2. Loud or silent** | Fails with an error | Returns plausible wrong values | Whether a semantic check (reconciliation, schema, eval) is mandatory |
| **3. Reversible** | Code only; `git revert` undoes it | Data written, messages sent, money spent | Where red lines sit; whether ship-then-revert is acceptable |
| **4. Verifiable in isolation** | Fixtures or a sandbox suffice | Needs the real account, device or production data | Cost and timing of verification; whether repairs must wait for a gap |
| **5. Ground truth available** | Source shows a count or a total | Nothing to compare against | Whether "fixed" can be decided automatically |
| **6. Runtime and cadence** | Local scheduler, CI, shared server; every few minutes to daily | | Ship path, concurrency with the main job, observation length, canary option |

Two practices apply to every program and are not variables: **least privilege** for the agent, and **treating logs, error messages and fetched pages as untrusted input**.

## 3. From scores to a starting autonomy level

| Level | The loop may | Use when |
|---|---|---|
| 0. Diagnose | Classify and explain; no changes | Failures are not yet observable, or variable 3 is irreversible and variable 5 has no ground truth |
| 1. Propose | Prepare a verified patch on a branch; owner approves | Company repo, deliver family, or thin evidence |
| 2. Auto-ship with revert | Ship allowlisted changes after gates; revert on recurrence | Reversible, verifiable, ground truth available |
| 3. Closed loop with canary | Same, plus staged rollout across targets or users | Serve family, or many independent targets |

Start at the family's level from §1. Go one level lower only when a variable contradicts the family default, for example a silent failure mode with no ground truth, or an irreversible side effect on the repair path. Promote after a clean track record (for example, 10 shipped fixes with no wrong revert).
