#!/usr/bin/env python3
"""Python runner and input validator for aut-local-sqlite-personal-tools."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "246",
  "slug": "aut-local-sqlite-personal-tools",
  "title": "Building Fast Local-First Personal Utilities Backed by SQLite",
  "description": "Architects fast, zero-ops local-first CLI and personal productivity tools backed by SQLite with WAL mode, parameterized queries, FTS5 full-text search, and versioned schema migrations.",
  "category": "Workflow Automation & Scripting",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Utility Domain & Entities",
      "detail": "Core tables, relationships, and search/query patterns (e.g., bookmarks, tasks, sync checkpoints, receipts)."
    },
    {
      "field": "Runtime & Language",
      "detail": "Python (`sqlite3`), Node.js (`better-sqlite3` / `node:sqlite`), or Go (`modernc.org/sqlite`)."
    },
    {
      "field": "Concurrency & Scale",
      "detail": "Whether multiple processes read/write concurrently and expected row count (thousands vs. millions)."
    },
    {
      "field": "Import / Export Formats",
      "detail": "JSON, CSV, or Markdown import/export requirements for data portability."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Configure Connection Pragmas",
      "actions": [
        "Open SQLite with `busy_timeout=5000`, `journal_mode=WAL`, `synchronous=NORMAL`, and `foreign_keys=ON`.",
        "Wrap connection creation in a single helper so every CLI subcommand and worker gets identical settings."
      ]
    },
    {
      "stepTitle": "Implement Versioned Schema Migrations",
      "actions": [
        "Read `PRAGMA user_version` on startup; apply pending SQL migration steps sequentially inside `BEGIN IMMEDIATE ... COMMIT`.",
        "Increment `PRAGMA user_version` atomically with each migration."
      ]
    },
    {
      "stepTitle": "Design Indexes and FTS5 Search",
      "actions": [
        "Add B-tree indexes on high-frequency filter/join columns (`created_at`, `status`, `external_id`).",
        "Create an `FTS5` virtual table (`USING fts5(title, body, content=...)`) with triggers for instant keyword search."
      ]
    },
    {
      "stepTitle": "Add Safe Export and Backup Commands",
      "actions": [
        "Provide a `backup` subcommand using `VACUUM INTO '<dest>'` or SQLite's online backup API.",
        "Provide JSON/CSV export (`--format json|csv`) so the user never feels locked into a binary file."
      ]
    },
    {
      "stepTitle": "Test Concurrency and Migrations",
      "actions": [
        "Write tests upgrading an empty DB and a v1 DB to the latest schema.",
        "Test concurrent reader + writer processes under WAL mode to verify zero `SQLITE_BUSY` failures."
      ]
    }
  ],
  "rules": [
    "Startup pragmas: `PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL; PRAGMA foreign_keys=ON; PRAGMA busy_timeout=5000;`.",
    "Safe backup command: `VACUUM INTO '/path/to/snapshot.sqlite'` creates a clean, defragmented, consistent copy even while WAL is active.",
    "Timestamp standard: store UTC ISO-8601 strings (`YYYY-MM-DDTHH:MM:SSZ`) or integer Unix epoch milliseconds consistently.",
    "Foreign keys gotcha: SQLite disables `foreign_keys` by default on every new connection; you MUST set `PRAGMA foreign_keys=ON` per connection."
  ],
  "pitfalls": [
    "Forgetting `PRAGMA foreign_keys=ON` on each connection, allowing orphaned child rows.",
    "Copying a WAL-mode `.sqlite` file with `cp` while `-wal` and `-shm` files hold uncommitted or uncheckpointed pages.",
    "Building dynamic `WHERE` clauses with f-strings instead of parameterized `?` bindings."
  ],
  "checklist": [
    "Centralized SQLite connection helper applying WAL, `busy_timeout`, and `foreign_keys=ON`.",
    "`PRAGMA user_version` migration runner tested from v0 to latest.",
    "Indexed tables (and `FTS5` if full-text search is needed) with parameterized queries only.",
    "Built-in `VACUUM INTO` backup and JSON/CSV export commands."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def export_markdown_report(payload: Dict[str, Any], out_path: Path) -> None:
    """Write a complete Markdown audit and checklist report to disk."""
    validation = validate_payload(payload)
    sections = [
        render_runbook(payload),
        "",
        "## Readiness Assessment",
        f"- Ready: {validation['ready']}",
        f"- Readiness Score: {validation['readinessPercent']}%",
        f"- Missing Fields: {', '.join(validation['missingFields']) or 'None'}",
        "",
        "## Key Rules & Guardrails",
    ]
    for rule in SKILL_SPEC["rules"]:
        sections.append(f"- {rule}")
    sections.append("")
    sections.append("## Common Pitfalls")
    for pitfall in SKILL_SPEC["pitfalls"]:
        sections.append(f"- {pitfall}")
    out_path.write_text("\n".join(sections) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
