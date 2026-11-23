# Developer setup: Windows

Machine-specific notes for Windows 11 shells (PowerShell 5.1 and Git Bash). Project rules live in [CLAUDE.md](../CLAUDE.md).

## Repository location
The repo lives in `C:\dev\tesseract-id`, outside OneDrive on purpose: build output (`.gradle`, `build/`, `.venv`) synced by OneDrive causes file locks and failed builds. See [C0 plan](plans/C0-foundations.md).

## JDK 25
JDK 25 (Temurin 25.0.5) is installed, but the user-level `JAVA_HOME` may still point to JDK 17. Every shell that builds `platform/` sets it first:

```powershell
$env:JAVA_HOME = 'C:\Program Files\Eclipse Adoptium\jdk-25.0.5.10002-hotspot'
$env:Path = "$env:JAVA_HOME\bin;$env:Path"
java -version   # expect 25.x
```

Git Bash equivalent:

```bash
export JAVA_HOME='/c/Program Files/Eclipse Adoptium/jdk-25.0.5.10002-hotspot'
export PATH="$JAVA_HOME/bin:$PATH"
```

## uv
uv (installed with winget) is not on every shell's PATH. Use the full path or prepend its folder:

```powershell
$uvDir = "$env:LOCALAPPDATA\Microsoft\WinGet\Packages\astral-sh.uv_Microsoft.Winget.Source_8wekyb3d8bbwe"
$env:Path = "$uvDir;$env:Path"
uv --version
```

Full path: `%LOCALAPPDATA%\Microsoft\WinGet\Packages\astral-sh.uv_Microsoft.Winget.Source_8wekyb3d8bbwe\uv.exe`.

## GitHub CLI
`C:\Program Files\GitHub CLI\gh.exe`. It works from agent shells but not from the Claude app's Terminal panel.

## Docker
Docker Desktop must be running for Testcontainers (platform tests) and for `deploy/local`.
