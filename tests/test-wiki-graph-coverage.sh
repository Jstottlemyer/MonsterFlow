#!/usr/bin/env bash
# Exercise Graphify 0.9.102's successful exit with incomplete coverage.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
trial=$(mktemp -d)
trap 'rm -rf "$trial"' EXIT
profile="$trial/profile"
out="$profile/Projects/wiki-graph"
mkdir -p "$profile/.local/bin" "$out/graphify-out" "$trial/vault"
echo old > "$out/graphify-out/graph.json"
echo previous > "$out/last-run.txt"
cat > "$profile/.local/bin/graphify" <<'MOCK'
#!/bin/bash
set -eu
case "$1" in
  --version) echo 'graphify 0.9.102' ;;
  extract)
    mkdir -p "$4/graphify-out"
    echo '{}' > "$4/graphify-out/graph.json"
    echo "$DIAGNOSTIC" >&2 ;;
  cluster-only) touch "$2/graphify-out/GRAPH_REPORT.md" ;;
esac
MOCK
chmod +x "$profile/.local/bin/graphify"
for diagnostic in '[graphify extract] semantic extraction is incomplete: one omitted note' \
  '[graphify extract] GRAPHIFY_BACKEND=none: skipping LLM work (2 non-code file(s) and LLM dedup kept out); indexing code only.' \
  '[graphify] WARNING: 1/2 semantic chunk(s) failed'; do
  status=0
  env HOME="$profile" MONSTERFLOW_REPO_DIR="$trial" OBSIDIAN_VAULT_PATH="$trial/vault" DIAGNOSTIC="$diagnostic" \
    /bin/bash "$root/scripts/wiki-graph.sh" --allow-semantic || status=$?
  test "$status" = 2
  test "$(cat "$out/graphify-out/graph.json")" = old
  test "$(cat "$out/last-run.txt")" = previous
  test -z "$(ls -A "$out/backups")"
done
