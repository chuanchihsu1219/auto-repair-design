# Self-repair

**<Project> repairs <scope> on its own and asks a human only for <owner-only decisions>.**

Designed with [auto-repair-design](https://github.com/<owner>/auto-repair-design).

## What it fixes without asking

- <e.g. UI selectors and wait times when the target app changes its layout>
- <e.g. navigation timing>

Every automatic fix passes the full test suite and a live run in an isolated copy before it ships, and is reverted automatically if the same failure returns during observation.

## What always goes to a human

- <e.g. data validation rules, credentials and login, writes to the database, the scheduler, the repair loop itself>
- Any change that adds a network destination, a credential or a permission.

## How you will hear about it

| Event | Notification |
|---|---|
| Fixed and shipped | <channel> |
| Fix reverted | <channel> |
| Needs approval | <channel> |
| Only a human can do this | <channel> |

## Controls

- Pause all repairs: `<command or file>`.
- Status: `<command>`.
- Design: [`docs/<spec>.md`](docs/<spec>.md).
