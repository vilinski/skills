#!/usr/bin/env bash
# Makes one zip file for each skill of a plugin. The zip file is for an upload to claude.ai.
# Usage:  scripts/build-zip.sh plugins/<name>
# Output: dist/<skill>-<version>.zip
set -euo pipefail

plugin_dir=${1:?"usage: scripts/build-zip.sh plugins/<name>"}
plugin_dir=${plugin_dir%/}
version=$(node -p "JSON.parse(require('fs').readFileSync(process.argv[1], 'utf8')).version" \
  "$plugin_dir/.claude-plugin/plugin.json")

mkdir -p dist
for skill_dir in "$plugin_dir"/skills/*/; do
  skill=$(basename "$skill_dir")
  out="$PWD/dist/$skill-$version.zip"
  rm -f "$out"
  (cd "$plugin_dir/skills" && zip -r -X -q "$out" "$skill" -x '*.DS_Store')
  echo "$out"
done
