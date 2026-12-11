"""Collect auto-repair results from each project's own records into results/RESULTS.md.

Only aggregate counts leave the private stores. Paths live in
scripts/sources.local.toml (gitignored); see sources.example.toml.

    python scripts/collect_results.py            # rewrite results/RESULTS.md
    python scripts/collect_results.py --check    # print, do not write

Adding a project: write a collector that returns a Metrics, register it in
COLLECTORS, and add a [projects.<key>] entry to sources.local.toml.
"""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
import tomllib
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "scripts" / "sources.local.toml"
OUTPUT = ROOT / "results" / "RESULTS.md"


@dataclass
class Metrics:
    name: str
    family: str
    live_since: str | None = None
    case_study: str | None = None
    name_zh: str | None = None
    family_zh: str | None = None
    first_record: str | None = None
    last_record: str | None = None
    detected: int = 0
    confirmed: int = 0  # shipped and passed observation
    shipped_unconfirmed: int = 0  # shipped, observation open or evidence insufficient
    reverted: int = 0
    escalated: int = 0  # reached the owner
    self_recovered: int = 0
    closed_no_change: int = 0
    failed_attempts: int = 0
    in_progress: int = 0
    notes: list[str] = field(default_factory=list)


def _base(cfg: dict) -> Metrics:
    return Metrics(
        name=cfg["name"], family=cfg["family"], live_since=cfg.get("live_since"),
        case_study=cfg.get("case_study"), name_zh=cfg.get("name_zh"), family_zh=cfg.get("family_zh"),
    )


def job_board_monitor(cfg: dict) -> Metrics:
    m = _base(cfg)
    db = sqlite3.connect(f"file:{cfg['store']}?mode=ro", uri=True)
    try:
        first, last, total = db.execute("SELECT min(created_at), max(created_at), count(*) FROM board_repairs").fetchone()
        m.first_record, m.last_record, m.detected = first, last, total
        for state, n in db.execute("SELECT state, count(*) FROM board_repairs GROUP BY state"):
            if state == "merged":
                m.confirmed += n
            elif state == "rolled_back":
                m.reverted += n
            elif state == "escalated":
                m.escalated += n
            elif state == "resolved":
                m.self_recovered += n
            elif state == "failed":
                m.failed_attempts += n
            elif state in ("shipped", "rechecking"):
                m.shipped_unconfirmed += n
            else:
                m.in_progress += n
    finally:
        db.close()
    return m


def app_collector(cfg: dict) -> Metrics:
    m = _base(cfg)
    path = Path(cfg["state"])
    if not path.exists():
        m.notes.append("repair loop not live yet")
        return m
    state = json.loads(path.read_text(encoding="utf-8"))
    items = [i for i in state.get("items", {}).values() if not i.get("drill")]  # rehearsals are not results
    m.detected = len(items)
    stamps = sorted(str(i.get("created_at")) for i in items if i.get("created_at"))
    m.first_record, m.last_record = (stamps[0], stamps[-1]) if stamps else (None, None)
    for item in items:
        status = item.get("status")
        events = {h.get("event") for h in item.get("history", [])}
        if "reverted" in events:
            m.reverted += 1
        if status == "confirmed":
            m.confirmed += 1
        elif status in ("observing", "unconfirmed"):
            m.shipped_unconfirmed += 1
        elif status in ("needs_user", "awaiting_approval"):
            m.escalated += 1
        elif status == "closed":
            m.closed_no_change += 1
        elif status == "rejected":
            m.escalated += 1
        else:
            m.in_progress += 1
    return m


COLLECTORS = {
    "job_board_monitor": job_board_monitor,
    "app_collector": app_collector,
}


def render(rows: list[Metrics], now: datetime) -> str:
    """The numbers block of RESULTS.md; the curated highlights around it are left alone."""
    out = [
        f"Counts as of {now:%Y-%m-%d}.",
        "",
        "| Project | Family | Records | Detected | Confirmed | Shipped, observing | Reverted | Escalated | Self-recovered | Failed attempts | Open |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for m in rows:
        span = f"{(m.first_record or '—')[:10]} → {(m.last_record or '—')[:10]}"
        out.append(
            f"| {m.name} | {m.family} | {span} | {m.detected} | {m.confirmed} | {m.shipped_unconfirmed} | "
            f"{m.reverted} | {m.escalated} | {m.self_recovered} | {m.failed_attempts} | {m.in_progress} |"
        )
    notes = [f"- **{m.name}**: {n}." for m in rows for n in m.notes]
    if notes:
        out += ["", "Notes:", "", *notes]
    return "\n".join(out)


README_TABLES = {
    "README.md": ("| Project | Family | Since | Cases | Confirmed fixes | Auto-reverted | Escalated to owner |", "name", "family"),
    "README.zh-TW.md": ("| 專案 | 大類 | 起始 | 案件 | 確認修好 | 自動撤回 | 交給擁有者 |", "name_zh", "family_zh"),
}
START, END = "<!-- results:start -->", "<!-- results:end -->"
NUM_START, NUM_END = "<!-- numbers:start -->", "<!-- numbers:end -->"


def replace_block(path: Path, start: str, end: str, body: str, ignore_first_line: bool = False) -> bool:
    text = path.read_text(encoding="utf-8")
    i, j = text.index(start) + len(start), text.index(end)
    old = text[i:j].strip("\n")
    if ignore_first_line and old.split("\n")[1:] == body.split("\n")[1:]:
        return False  # only the date changed
    new = text[:i] + "\n" + body + "\n" + text[j:]
    if new == text:
        return False
    path.write_text(new, encoding="utf-8", newline="\n")
    return True


def readme_table(rows: list[Metrics], header: str, name_attr: str, family_attr: str) -> str:
    lines = [header, "|---|---|---|---|---|---|---|"]
    for m in rows:
        name = getattr(m, name_attr) or m.name
        family = getattr(m, family_attr) or m.family
        if m.case_study:
            name = f"[{name}]({m.case_study})"
        since = m.live_since or (m.first_record or "")[:10] or "—"
        cells = ["—"] * 4 if m.detected == 0 else [str(m.detected), str(m.confirmed), str(m.reverted), str(m.escalated)]
        lines.append("| " + " | ".join([name, family, since, *cells]) + " |")
    return "\n".join(lines)


def update_readmes(rows: list[Metrics]) -> list[str]:
    changed = []
    for fname, (header, name_attr, family_attr) in README_TABLES.items():
        if replace_block(ROOT / fname, START, END, readme_table(rows, header, name_attr, family_attr)):
            changed.append(fname)
    return changed


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="print instead of writing")
    args = parser.parse_args()
    if not SOURCES.exists():
        print(f"missing {SOURCES.relative_to(ROOT)}; copy sources.example.toml", file=sys.stderr)
        return 2
    config = tomllib.loads(SOURCES.read_text(encoding="utf-8"))
    rows = []
    for key, cfg in config.get("projects", {}).items():
        collector = COLLECTORS[cfg["collector"]]
        try:
            rows.append(collector(cfg))
        except Exception as exc:  # one broken source must not hide the others
            m = Metrics(name=cfg.get("name", key), family=cfg.get("family", "?"))
            m.notes.append(f"collector failed: {type(exc).__name__}")
            rows.append(m)
    text = render(rows, datetime.now(timezone.utc))
    if args.check:
        print(text)
    else:
        if replace_block(OUTPUT, NUM_START, NUM_END, text, ignore_first_line=True):
            print(f"updated {OUTPUT.relative_to(ROOT)}")
        for fname in update_readmes(rows):
            print(f"updated {fname}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
