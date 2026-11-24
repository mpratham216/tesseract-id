# Idempotent: point git at the tracked hooks in scripts/hooks (git for Windows runs the sh hook).
# Native stderr (git warnings) is not an error; only exit codes are checked.
$ErrorActionPreference = 'Continue'
$root = git rev-parse --show-toplevel
if ($LASTEXITCODE -ne 0) { exit 1 }
Set-Location $root
git config core.hooksPath scripts/hooks
if ($LASTEXITCODE -ne 0) { exit 1 }
Write-Host 'hooks installed (core.hooksPath=scripts/hooks)'
