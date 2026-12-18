#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="246"
SKILL_SLUG="aut-local-sqlite-personal-tools"
REPO_URL="https://github.com/vbc-official/aut-local-sqlite-personal-tools.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Utility Domain & Entities" "Core tables, relationships, and search/query patterns (e.g., bookmarks, tasks, sync checkpoints, receipts)."
  printf '  - %s: %s\n' "Runtime & Language" "Python (`sqlite3`), Node.js (`better-sqlite3` / `node:sqlite`), or Go (`modernc.org/sqlite`)."
  printf '  - %s: %s\n' "Concurrency & Scale" "Whether multiple processes read/write concurrently and expected row count (thousands vs. millions)."
  printf '  - %s: %s\n' "Import / Export Formats" "JSON, CSV, or Markdown import/export requirements for data portability."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Centralized SQLite connection helper applying WAL, `busy_timeout`, and `foreign_keys=ON`."
  printf '%s\n' "2. [ ] `PRAGMA user_version` migration runner tested from v0 to latest."
  printf '%s\n' "3. [ ] Indexed tables (and `FTS5` if full-text search is needed) with parameterized queries only."
  printf '%s\n' "4. [ ] Built-in `VACUUM INTO` backup and JSON/CSV export commands."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
