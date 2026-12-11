# Architecture

**Copy a template into each project instead of depending on a shared framework: the flow is the same everywhere, the adapter is project-specific, and the repair loop runs as its own process so a broken program cannot take its repairer down with it.**

## 1. Why a template, not a shared library

| Option | Upside | Downside |
|---|---|---|
| Shared repair service or package | One place to improve | Every project breaks when it breaks; published projects cannot stand alone |
| Repair module inside the main program | Simple to start | Fails together with the program; can reach its own safeguards |
| **Template copied per project (recommended)** | Self-contained; adapter fits the project | Template improvements do not flow back automatically |

Mitigate the downside by stamping the template version in each project's spec (`Template: auto-repair-design vX.Y`), so a later session can diff and upgrade.

## 2. The 8-stage flow

The stages follow the self-healing loop described for data and AI pipelines (detect, triage, diagnose, plan, approve, remediate, verify, learn). Each stage names who acts.

| # | Stage | Who | Output |
|---|---|---|---|
| 1 | **Detect** | Main program | A failure record with fingerprint and evidence |
| 2 | **Triage** | Loop | Class (external, uncontrollable, fixable, unknown); merge with an open incident; decide whether to queue |
| 3 | **Diagnose** | Agent (read-only) | Root cause with quotes from evidence |
| 4 | **Plan** | Agent | A patch in an isolated worktree, plus its claimed status (fixed, proposal, no change, needs owner, not fixable) |
| 5 | **Approve** | Loop (policy) or owner | Auto-ship if the patch is allowlisted and passes the three questions; otherwise ask |
| 6 | **Remediate** | Loop | Commit or PR on the production branch, in a free gap |
| 7 | **Verify** | Loop | Gates before shipping; observation window after |
| 8 | **Learn** | Loop | Confirm, revert or escalate; record the outcome and metrics |

The agent appears only in stages 3–4. Every decision about permission, evidence and approval belongs to the loop.

## 3. The adapter: six capabilities each project provides

| Capability | Question it answers | Example: app collector on an emulator | Example: job-board monitor |
|---|---|---|---|
| **Signal** | Where are failures, and how are repeats recognised? | Incident table, fingerprint = error class + screen | Anomaly table per board, fingerprint = board + signal |
| **Evidence** | What does the agent read? | Run folder: logs, screenshots, UI dumps | Fetch logs, page snapshots, sample postings |
| **Test** | How do we prove nothing regressed? | `pytest` | `node --test` with frozen red-line tests |
| **Probe** | How do we run it for real, in isolation? | Boot the emulator from the read-only seed and collect once in a worktree | Dry-run the board from a worktree through the real browser |
| **Ship** | How does a fix go live? | Commit to local `main` | Fast-forward `main`, push |
| **Revert** | How do we undo it? | `git revert` | `git revert`, or redeploy the previous extension version |

The spec lists these six concretely; that is the part the owner confirms in step 6.

## 4. Running the loop separately

- **Separate scheduled task or process** from the main program. Same repo, different entry point (for example `python -m app repair-tick`).
- **Shared lock**: the loop takes the same lock as the main program, so a repair never overlaps a run.
- **State outside the canonical store**: a small state file (queue, attempts, observations) written atomically; the loop never writes the program's database.
- **Worktrees** for every attempt; the production checkout changes only at ship time.
- **Pause switch**: a file such as `.runtime/repair/PAUSED`.
- **No visible windows**: background tasks start without a console (platform-specific; on Windows wrap in `conhost --headless` or use `pythonw`).

## 5. Calling the agent

**Treat the agent as a function: evidence and a code snapshot in, a structured result out.**

- Non-interactive CLI call with only the tools it needs, for example:
  `claude -p --output-format json --tools Read,Edit,Write,Grep,Glob --disallowedTools Bash --setting-sources "" --strict-mcp-config --no-session-persistence --max-budget-usd 5 --model <explicit> --effort <explicit>`
- With settings disabled, user-level defaults no longer apply: put the output language and any style rules in the prompt or `--system-prompt`.
- Name the model and effort explicitly; account defaults change between releases.
- Working directory is the worktree; edits outside it are rejected by the loop.
- The prompt embeds evidence as quoted data and states the allowlist and red lines; the loop still enforces them by diffing.
- Require a JSON result with status, root cause, files changed and the verification the agent expects; validate it against a schema.
