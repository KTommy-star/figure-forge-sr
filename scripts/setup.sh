#!/bin/bash
# Thin wrapper kept for existing callers; the cross-platform work happens in setup.cjs.
set -euo pipefail
cd "$(dirname "$0")/.."
exec node scripts/setup.cjs "$@"
