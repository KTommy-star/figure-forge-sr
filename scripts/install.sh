#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
base="${1:-$HOME/.agents/skills}"
dest="$base/figure-forge-sr"
mkdir -p "$base"
mkdir "$dest"
cp -R SKILL.md agents scripts examples references tests package*.json "$dest/"
if [[ -d .tools && -d node_modules ]]; then
  cp -R .tools node_modules "$dest/"
else
  bash "$dest/scripts/setup.sh"
fi
echo "$dest"
