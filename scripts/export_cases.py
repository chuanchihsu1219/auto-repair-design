"""Export repair cases from each project's private records for the monthly write-up.

The output goes to results/.drafts/ (gitignored) and still contains raw agent
summaries with real site names. It is input for a drafting session that
selects and anonymises cases; it is never published as is.

    python scripts/export_cases.py --since 2026-12-01
"""

from __future__ import annotations

import argparse
import json
import sqlite3
import tomllib
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "scripts" / "sources.local.toml"
DRAFTS = ROOT / "results" / ".drafts"

# Which outcome bucket a case belongs to in the write-up.
BUCKETS = {
    "fixed_without_asking": "Shipped automatically and confirmed",
    "caught_own_mistake": "Shipped, then reverted by the loop",
    "stopped_at_boundary": "Escalated to the owner",
}


def job_board_cases(cfg: dict, since: str) -> list[dict]:
    db = sqlite3.connect(f"file:{cfg['store']}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    try:
        rows = db.execute(
            "SELECT id, board_id, signal, scope, kind, state, reason, needs_user, agent_summary, recheck, created_at "
            "FROM board_repairs WHERE created_at >= ? AND state IN ('merged','rolled_back','escalated') ORDER BY id",
            (since,),
        ).fetchall()
    finally:
        db.close()
    bucket = {"merged": "fixed_without_asking", "rolled_back": "caught_own_mistake", "escalated": "stopped_at_boundary"}
    out = []
    for r in rows:
        summary = r["agent_summary"]
        try:
            summary = json.loads(summary) if summary else None
        except json.JSONDecodeError:
            pass
        out.append({
            "project": cfg["name"], "id": r["id"], "bucket": bucket[r["state"]], "target": r["board_id"],
            "signal": r["signal"], "reason": r["reason"], "recheck": r["recheck"], "created_at": r["created_at"],
            "agent": summary,
        })
    return out


def app_collector_cases(cfg: dict, since: str) -> list[dict]:
    path = Path(cfg["state"])
    if not path.exists():
        return []
    state = json.loads(path.read_text(encoding="utf-8"))
    bucket = {"confirmed": "fixed_without_asking", "needs_user": "stopped_at_boundary",
              "awaiting_approval": "stopped_at_boundary", "rejected": "stopped_at_boundary"}
    out = []
    for item in state.get("items", {}).values():
        if item.get("drill") or str(item.get("created_at", "")) < since:
            continue
        events = [h.get("event") for h in item.get("history", [])]
        b = "caught_own_mistake" if "reverted" in events else bucket.get(item.get("status"))
        if b is None:
            continue
        out.append({
            "project": cfg["name"], "id": item.get("id"), "bucket": b, "target": item.get("fingerprint"),
            "category": item.get("category"), "status": item.get("status"), "created_at": item.get("created_at"),
            "history": item.get("history", [])[-12:], "attempts": item.get("attempts"),
        })
    return out


EXPORTERS = {"job_board_monitor": job_board_cases, "app_collector": app_collector_cases}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--since", required=True, help="ISO date; cases created on or after it")
    args = parser.parse_args()
    config = tomllib.loads(SOURCES.read_text(encoding="utf-8"))
    cases = []
    for cfg in config.get("projects", {}).values():
        cases += EXPORTERS[cfg["collector"]](cfg, args.since)
    DRAFTS.mkdir(parents=True, exist_ok=True)
    out = DRAFTS / f"cases-{date.today():%Y-%m}.json"
    out.write_text(json.dumps({"since": args.since, "buckets": BUCKETS, "cases": cases}, ensure_ascii=False, indent=1), encoding="utf-8")
    counts = {b: sum(c["bucket"] == b for c in cases) for b in BUCKETS}
    print(f"wrote {out.relative_to(ROOT)}: {counts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
