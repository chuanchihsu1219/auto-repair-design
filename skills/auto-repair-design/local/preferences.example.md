# Personal defaults (example)

Copy to `preferences.md` in this folder (gitignored) and edit. The skill reads it before step 3 and treats each line as a default it may apply without asking, and says which ones it applied.

## Communication

- Reply language: English.
- Spec style: conclusion first, one-sentence headlines, short bullets.

## Trade-off defaults

- Repair timing: nearest free gap between scheduled runs.
- Trigger: first occurrence for fixable and unknown errors.
- Intermittent internal errors: always root-cause.
- Notifications: keep current, add repair outcomes.
- Missing vs suspicious value: prefer a gap.

## Boundaries

- Models allowed for company code: <…>. Never send confidential data to: <…>.
- Agent CLI calls: name `--model` and `--effort` explicitly.
- Background tasks must not open console windows.

## Git

- Commit with explicit paths; push only to repos listed here: <…>.
