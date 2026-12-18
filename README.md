# Building Fast Local-First Personal Utilities Backed by SQLite (Xây dựng công cụ cá nhân Local-First tốc độ cao với SQLite)

> **Category / Danh mục:** Workflow Automation & Scripting | **Repository:** `vbc-official/aut-local-sqlite-personal-tools` | **License:** MIT

- **EN:** Architects fast, zero-ops local-first CLI and personal productivity tools backed by SQLite with WAL mode, parameterized queries, FTS5 full-text search, and versioned schema migrations.
- **VI:** **Xây dựng công cụ cá nhân Local-First tốc độ cao với SQLite** - Kiến trúc ứng dụng CLI và tiện ích năng suất cá nhân chạy cục bộ dùng SQLite ở chế độ WAL, truy vấn tham số hóa, tìm kiếm toàn văn FTS5 và di trú schema có phiên bản.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Building Fast Local-First Personal Utilities Backed by SQLite** (**Xây dựng công cụ cá nhân Local-First tốc độ cao với SQLite**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- Building local-first trackers, bookmark managers, expense ledgers, or automation state stores without running a database server.
- Replacing slow, corruption-prone JSON/CSV flat files with transactional SQLite storage.
- Adding instant full-text search (`FTS5`) and structured querying to personal notes, logs, or scraped datasets.
- Ensuring concurrent cron jobs or CLI invocations never hit `database is locked` errors.

**Sample Prompts (EN / VI):**
- *"Use `aut-local-sqlite-personal-tools` to execute Building Fast Local-First Personal Utilities Backed by SQLite for my current project."*
- *"Áp dụng skill `aut-local-sqlite-personal-tools` (Xây dựng công cụ cá nhân Local-First tốc độ cao với SQLite) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Building Fast Local-First Personal Utilities Backed by SQLite."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Enable `PRAGMA journal_mode=WAL;`, `PRAGMA foreign_keys=ON;`, and `PRAGMA busy_timeout=5000;` on every connection.
- Always use parameterized SQL placeholders (`?` or `:name`); never interpolate user input into SQL strings.
- Track schema versions via `PRAGMA user_version` and run forward migrations inside an explicit transaction at startup.
- Keep the database in an XDG/AppData location (`~/.local/share/<app>/db.sqlite`) and back it up using `sqlite3 .backup` or `VACUUM INTO`.

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **Utility Domain & Entities** | Core tables, relationships, and search/query patterns (e.g., bookmarks, tasks, sync checkpoints, receipts). |
| **Runtime & Language** | Python (`sqlite3`), Node.js (`better-sqlite3` / `node:sqlite`), or Go (`modernc.org/sqlite`). |
| **Concurrency & Scale** | Whether multiple processes read/write concurrently and expected row count (thousands vs. millions). |
| **Import / Export Formats** | JSON, CSV, or Markdown import/export requirements for data portability. |

**Sample JSON Payload (`input.json`):**
```json
{
  "Utility Domain & Entities": "<Core tables, relationships, and search/query pat>",
  "Runtime & Language": "<Python (`sqlite3`), Node.js (`better-sqlite3` / >",
  "Concurrency & Scale": "<Whether multiple processes read/write concurrent>",
  "Import / Export Formats": "<JSON, CSV, or Markdown import/export requirement>"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

### Step 1: Configure Connection Pragmas
  - Open SQLite with `busy_timeout=5000`, `journal_mode=WAL`, `synchronous=NORMAL`, and `foreign_keys=ON`.
  - Wrap connection creation in a single helper so every CLI subcommand and worker gets identical settings.

### Step 2: Implement Versioned Schema Migrations
  - Read `PRAGMA user_version` on startup; apply pending SQL migration steps sequentially inside `BEGIN IMMEDIATE ... COMMIT`.
  - Increment `PRAGMA user_version` atomically with each migration.

### Step 3: Design Indexes and FTS5 Search
  - Add B-tree indexes on high-frequency filter/join columns (`created_at`, `status`, `external_id`).
  - Create an `FTS5` virtual table (`USING fts5(title, body, content=...)`) with triggers for instant keyword search.

### Step 4: Add Safe Export and Backup Commands
  - Provide a `backup` subcommand using `VACUUM INTO '<dest>'` or SQLite's online backup API.
  - Provide JSON/CSV export (`--format json|csv`) so the user never feels locked into a binary file.

### Step 5: Test Concurrency and Migrations
  - Write tests upgrading an empty DB and a v1 DB to the latest schema.
  - Test concurrent reader + writer processes under WAL mode to verify zero `SQLITE_BUSY` failures.

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- Startup pragmas: `PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL; PRAGMA foreign_keys=ON; PRAGMA busy_timeout=5000;`.
- Safe backup command: `VACUUM INTO '/path/to/snapshot.sqlite'` creates a clean, defragmented, consistent copy even while WAL is active.
- Timestamp standard: store UTC ISO-8601 strings (`YYYY-MM-DDTHH:MM:SSZ`) or integer Unix epoch milliseconds consistently.
- Foreign keys gotcha: SQLite disables `foreign_keys` by default on every new connection; you MUST set `PRAGMA foreign_keys=ON` per connection.

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Forgetting `PRAGMA foreign_keys=ON` on each connection, allowing orphaned child rows.
- [!] Copying a WAL-mode `.sqlite` file with `cp` while `-wal` and `-shm` files hold uncommitted or uncheckpointed pages.
- [!] Building dynamic `WHERE` clauses with f-strings instead of parameterized `?` bindings.

### Verification Checklist
- [ ] Centralized SQLite connection helper applying WAL, `busy_timeout`, and `foreign_keys=ON`.
- [ ] `PRAGMA user_version` migration runner tested from v0 to latest.
- [ ] Indexed tables (and `FTS5` if full-text search is needed) with parameterized queries only.
- [ ] Built-in `VACUUM INTO` backup and JSON/CSV export commands.

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/aut-local-sqlite-personal-tools.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\aut-local-sqlite-personal-tools` (Windows) or `~/.gemini/config/plugins/aut-local-sqlite-personal-tools` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/aut-local-sqlite-personal-tools/` into `.agents/skills/aut-local-sqlite-personal-tools` or `.claude/skills/aut-local-sqlite-personal-tools`.

### Repository Layout / Cấu trúc tệp
```text
aut-local-sqlite-personal-tools/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/aut-local-sqlite-personal-tools/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
