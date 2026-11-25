#!/bin/sh
# Idempotent: point git at the tracked hooks in scripts/hooks.
set -eu
cd "$(git rev-parse --show-toplevel)"
chmod +x scripts/hooks/pre-commit
git config core.hooksPath scripts/hooks
echo "hooks installed (core.hooksPath=scripts/hooks)"
