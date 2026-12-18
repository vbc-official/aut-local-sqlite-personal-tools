---
name: aut-local-sqlite-personal-tools
description: >-
  Use when: Building local-first trackers, bookmark managers, expense ledgers, or automation state stores without running a database server. Architects fast, zero-ops local-first CLI and personal productivity tools backed by SQLite with WAL mode, parameterized queries, FTS5 full-text search, and versioned schema migrations. Produces: Centralized SQLite connection helper applying WAL, `busy_timeout`, and `foreign_keys=ON`. | Kích hoạt khi cần: Xây dựng công cụ cá nhân Local-First tốc độ cao với SQLite - Kiến trúc ứng dụng CLI và tiện ích năng suất cá nhân chạy cục bộ dùng SQLite ở chế độ WAL, truy vấn tham số hóa, tìm kiếm toàn văn FTS5 và di trú schema có phiên bản..
---

# Building Fast Local-First Personal Utilities Backed by SQLite (Xây dựng công cụ cá nhân Local-First tốc độ cao với SQLite)

> **Language Rule / Quy tắc ngôn ngữ:** Respond in the user's language (English or Vietnamese) or bilingually when requested.
> **Category / Danh mục:** Workflow Automation & Scripting | **Repository:** `vbc-official/aut-local-sqlite-personal-tools`
> **VI Summary:** Kiến trúc ứng dụng CLI và tiện ích năng suất cá nhân chạy cục bộ dùng SQLite ở chế độ WAL, truy vấn tham số hóa, tìm kiếm toàn văn FTS5 và di trú schema có phiên bản.

## 1. When to Use / Khi nào kích hoạt
- Building local-first trackers, bookmark managers, expense ledgers, or automation state stores without running a database server.
- Replacing slow, corruption-prone JSON/CSV flat files with transactional SQLite storage.
- Adding instant full-text search (`FTS5`) and structured querying to personal notes, logs, or scraped datasets.
- Ensuring concurrent cron jobs or CLI invocations never hit `database is locked` errors.

## 2. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn
- Enable `PRAGMA journal_mode=WAL;`, `PRAGMA foreign_keys=ON;`, and `PRAGMA busy_timeout=5000;` on every connection.
- Always use parameterized SQL placeholders (`?` or `:name`); never interpolate user input into SQL strings.
- Track schema versions via `PRAGMA user_version` and run forward migrations inside an explicit transaction at startup.
- Keep the database in an XDG/AppData location (`~/.local/share/<app>/db.sqlite`) and back it up using `sqlite3 .backup` or `VACUUM INTO`.

## 3. Required Inputs / Dữ liệu đầu vào
| Input Field | Requirement & Format |
| :--- | :--- |
| **Utility Domain & Entities** | Core tables, relationships, and search/query patterns (e.g., bookmarks, tasks, sync checkpoints, receipts). |
| **Runtime & Language** | Python (`sqlite3`), Node.js (`better-sqlite3` / `node:sqlite`), or Go (`modernc.org/sqlite`). |
| **Concurrency & Scale** | Whether multiple processes read/write concurrently and expected row count (thousands vs. millions). |
| **Import / Export Formats** | JSON, CSV, or Markdown import/export requirements for data portability. |

## 4. Step-by-Step Workflow / Quy trình thực hiện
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

## 5. Rules, Formulas & Guardrails / Quy tắc kiểm soát
- Startup pragmas: `PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL; PRAGMA foreign_keys=ON; PRAGMA busy_timeout=5000;`.
- Safe backup command: `VACUUM INTO '/path/to/snapshot.sqlite'` creates a clean, defragmented, consistent copy even while WAL is active.
- Timestamp standard: store UTC ISO-8601 strings (`YYYY-MM-DDTHH:MM:SSZ`) or integer Unix epoch milliseconds consistently.
- Foreign keys gotcha: SQLite disables `foreign_keys` by default on every new connection; you MUST set `PRAGMA foreign_keys=ON` per connection.

## 6. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu
### Common Pitfalls to Avoid
- [!] Forgetting `PRAGMA foreign_keys=ON` on each connection, allowing orphaned child rows.
- [!] Copying a WAL-mode `.sqlite` file with `cp` while `-wal` and `-shm` files hold uncommitted or uncheckpointed pages.
- [!] Building dynamic `WHERE` clauses with f-strings instead of parameterized `?` bindings.

### Verification Checklist
- [ ] Centralized SQLite connection helper applying WAL, `busy_timeout`, and `foreign_keys=ON`.
- [ ] `PRAGMA user_version` migration runner tested from v0 to latest.
- [ ] Indexed tables (and `FTS5` if full-text search is needed) with parameterized queries only.
- [ ] Built-in `VACUUM INTO` backup and JSON/CSV export commands.
