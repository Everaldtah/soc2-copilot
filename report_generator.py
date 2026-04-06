"""
report_generator.py
-------------------
Generates a formatted Markdown/text audit-readiness report for SOC 2 Copilot.

The report includes:
  - A cover summary with company name, generation date, and overall readiness score
  - A per-category readiness table
  - A detailed section for every control (status, description, requirement, evidence)
  - An appendix listing all open tasks

Usage (standalone):
    python report_generator.py          # prints report to stdout
    python report_generator.py out.md   # writes to file
"""

from __future__ import annotations

import os
import sys
from datetime import datetime, timezone
from typing import Optional

from dotenv import load_dotenv

import database as db

load_dotenv()

COMPANY_NAME: str = os.getenv("COMPANY_NAME", "Your Company")
AUDIT_TARGET_DATE: str = os.getenv("AUDIT_TARGET_DATE", "TBD")

# Status display helpers
_STATUS_LABEL = {
    "complete": "COMPLETE",
    "in_progress": "IN PROGRESS",
    "needs_review": "NEEDS REVIEW",
    "not_started": "NOT STARTED",
}

_STATUS_ICON = {
    "complete": "[x]",
    "in_progress": "[~]",
    "needs_review": "[?]",
    "not_started": "[ ]",
}


def _bar(pct: float, width: int = 20) -> str:
    """Render a simple ASCII progress bar."""
    filled = round(pct / 100 * width)
    return "[" + "#" * filled + "-" * (width - filled) + "]"


def _section(title: str, level: int = 2) -> str:
    prefix = "#" * level
    return f"\n{prefix} {title}\n"


def generate_report(
    controls: Optional[list[dict]] = None,
    stats: Optional[dict] = None,
    tasks: Optional[list[dict]] = None,
) -> str:
    """
    Build and return the full audit-readiness report as a string.

    If `controls`, `stats`, or `tasks` are omitted, they are fetched from
    the database automatically so the function can also be called without
    arguments.
    """
    if controls is None:
        controls = db.get_all_controls()
    if stats is None:
        stats = db.get_readiness_stats()
    if tasks is None:
        tasks = db.get_all_tasks()

    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines: list[str] = []

    # ------------------------------------------------------------------
    # Title block
    # ------------------------------------------------------------------
    lines.append("# SOC 2 Audit Readiness Report")
    lines.append("")
    lines.append(f"**Company:** {COMPANY_NAME}  ")
    lines.append(f"**Generated:** {now_utc}  ")
    lines.append(f"**Audit Target Date:** {AUDIT_TARGET_DATE}  ")
    lines.append("")
    lines.append("---")

    # ------------------------------------------------------------------
    # Executive Summary
    # ------------------------------------------------------------------
    lines.append(_section("Executive Summary"))

    overall = stats["overall_readiness_pct"]
    lines.append(
        f"**Overall Readiness Score: {overall}%** "
        f"{_bar(overall)}"
    )
    lines.append("")
    lines.append(
        f"| Metric | Count |"
        f"\n|--------|-------|"
        f"\n| Total Controls | {stats['total_controls']} |"
        f"\n| Complete | {stats['complete']} |"
        f"\n| In Progress | {stats['in_progress']} |"
        f"\n| Needs Review | {stats['needs_review']} |"
        f"\n| Not Started | {stats['not_started']} |"
    )
    lines.append("")

    # ------------------------------------------------------------------
    # Per-category readiness table
    # ------------------------------------------------------------------
    lines.append(_section("Readiness by Category"))
    lines.append(
        "| Category | Controls | Complete | In Progress | Needs Review | Not Started | Score |"
    )
    lines.append(
        "|----------|----------|----------|-------------|--------------|-------------|-------|"
    )
    for cat in stats["category_breakdown"]:
        lines.append(
            f"| {cat['category']} "
            f"| {cat['total']} "
            f"| {cat['complete']} "
            f"| {cat['in_progress']} "
            f"| {cat['needs_review']} "
            f"| {cat['not_started']} "
            f"| {cat['readiness_pct']}% |"
        )
    lines.append("")

    # ------------------------------------------------------------------
    # Detailed control listing, grouped by category
    # ------------------------------------------------------------------
    lines.append(_section("Control Details"))

    # Group controls by category
    by_category: dict[str, list[dict]] = {}
    for ctrl in controls:
        by_category.setdefault(ctrl["category"], []).append(ctrl)

    for category in sorted(by_category.keys()):
        lines.append(_section(f"Category: {category}", level=3))
        cat_controls = by_category[category]

        for ctrl in cat_controls:
            status_key = ctrl["status"]
            icon = _STATUS_ICON.get(status_key, "[ ]")
            label = _STATUS_LABEL.get(status_key, status_key.upper())

            lines.append(f"#### {icon} {ctrl['name']}")
            lines.append("")
            lines.append(f"**Status:** {label}  ")
            lines.append(f"**Last Updated:** {ctrl.get('updated_at', 'N/A')}  ")
            lines.append("")
            lines.append(f"**Description:**  ")
            lines.append(f"> {ctrl['description']}")
            lines.append("")
            lines.append(f"**Requirement:**  ")
            lines.append(f"> {ctrl['requirement']}")
            lines.append("")

            # Evidence items
            evidence_items = db.get_evidence_for_control(ctrl["id"])
            if evidence_items:
                lines.append(f"**Evidence Items ({len(evidence_items)}):**")
                lines.append("")
                lines.append("| # | Type | Description | URL | Collected By | Date |")
                lines.append("|---|------|-------------|-----|--------------|------|")
                for i, ev in enumerate(evidence_items, start=1):
                    url_display = f"[link]({ev['url']})" if ev.get("url") else "—"
                    desc_safe = ev["description"].replace("|", "\\|")
                    lines.append(
                        f"| {i} "
                        f"| {ev['evidence_type']} "
                        f"| {desc_safe} "
                        f"| {url_display} "
                        f"| {ev['collected_by']} "
                        f"| {ev['collected_at'][:10]} |"
                    )
            else:
                lines.append("**Evidence Items:** _No evidence collected yet._")

            lines.append("")
            lines.append("---")
            lines.append("")

    # ------------------------------------------------------------------
    # Open tasks appendix
    # ------------------------------------------------------------------
    lines.append(_section("Open Tasks"))

    open_tasks = [t for t in tasks if t.get("status") == "open"]
    if open_tasks:
        lines.append("| Task ID | Control | Assigned To | Due Date | Notes |")
        lines.append("|---------|---------|-------------|----------|-------|")
        for t in open_tasks:
            notes_safe = (t.get("notes") or "").replace("|", "\\|")
            lines.append(
                f"| {t['id']} "
                f"| {t.get('control_name', t['control_id'])} "
                f"| {t['assigned_to']} "
                f"| {t['due_date']} "
                f"| {notes_safe} |"
            )
    else:
        lines.append("_No open tasks._")

    lines.append("")

    # ------------------------------------------------------------------
    # Footer
    # ------------------------------------------------------------------
    lines.append("---")
    lines.append("")
    lines.append(
        "_This report was generated by **SOC 2 Copilot**. "
        "It is intended as an internal readiness tracking tool and does not "
        "constitute a formal SOC 2 audit opinion or certification._"
    )
    lines.append("")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    db.init_db()
    report = generate_report()
    if len(sys.argv) > 1:
        out_path = sys.argv[1]
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(report)
        print(f"Report written to {out_path}")
    else:
        print(report)
