import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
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
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
