#!/usr/bin/env bash
# 每日校准 + 漂移对比。非 ok 退出码 2 便于告警。
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

REPORTS=reports
mkdir -p "$REPORTS"
TODAY=$(date +%Y-%m-%d)
TODAY_REPORT="$REPORTS/$TODAY.json"

python -m promptlens calibrate \
  --rubric "${RUBRIC:-qa-correctness}" \
  --items "${ITEMS:-data/items.jsonl}" \
  --verdicts "${VERDICTS:-data/verdicts.jsonl}" \
  --gold "${GOLD:-data/gold.jsonl}" \
  --lengths --per-judge --json --out "$TODAY_REPORT"

PREV=$(ls -1 "$REPORTS"/*.json 2>/dev/null | grep -v "$TODAY.json" | tail -1 || true)
if [ -n "$PREV" ]; then
  python -m promptlens drift --prev "$PREV" --cur "$TODAY_REPORT"
fi
