<#
.SYNOPSIS
PowerShell runner for standalone skill repository aut-local-sqlite-personal-tools.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/aut-local-sqlite-personal-tools'
)

$ErrorActionPreference = 'Stop'
$SkillId = '246'
$SkillSlug = 'aut-local-sqlite-personal-tools'
$RepoUrl = 'https://github.com/vbc-official/aut-local-sqlite-personal-tools.git'

$RequiredInputs = @(
    @{ Field = 'Utility Domain & Entities'; Detail = 'Core tables, relationships, and search/query patterns (e.g., bookmarks, tasks, sync checkpoints, receipts).' },
    @{ Field = 'Runtime & Language'; Detail = 'Python (`sqlite3`), Node.js (`better-sqlite3` / `node:sqlite`), or Go (`modernc.org/sqlite`).' },
    @{ Field = 'Concurrency & Scale'; Detail = 'Whether multiple processes read/write concurrently and expected row count (thousands vs. millions).' },
    @{ Field = 'Import / Export Formats'; Detail = 'JSON, CSV, or Markdown import/export requirements for data portability.' }
)
$Checklist = @(
    'Centralized SQLite connection helper applying WAL, `busy_timeout`, and `foreign_keys=ON`.',
    '`PRAGMA user_version` migration runner tested from v0 to latest.',
    'Indexed tables (and `FTS5` if full-text search is needed) with parameterized queries only.',
    'Built-in `VACUUM INTO` backup and JSON/CSV export commands.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Building Fast Local-First Personal Utilities Backed by SQLite'
            Category = 'Workflow Automation & Scripting'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
