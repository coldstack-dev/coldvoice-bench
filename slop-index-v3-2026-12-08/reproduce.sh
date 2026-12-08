#!/usr/bin/env bash
# Reproduce ColdVoice Rewrite v3 (9B) vs v2 vs Stock Qwen3.5-9B on the official unmodified MIT-licensed Slop Index harness.
# Verifies SHA-256 of outputs.jsonl, clones hgaddipati1118/slop-index at the exact pinned commit,
# and runs unmodified harness/score.py on all 1,680 raw generations.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PINNED_COMMIT="6cc469b881efe5a3ed0c4b4becc6f420dfa7b237"
WORK_DIR="${1:-$(mktemp -d -t slop-index-v3-repro-XXXXXX)}"

echo "[1/3] Verifying SHA-256 of outputs.jsonl..."
(cd "$HERE" && sha256sum --strict --check SHA256SUMS | grep outputs.jsonl)

echo "[2/3] Cloning hgaddipati1118/slop-index at $PINNED_COMMIT into $WORK_DIR..."
git clone -q https://github.com/hgaddipati1118/slop-index.git "$WORK_DIR/slop-index"
git -C "$WORK_DIR/slop-index" checkout -q "$PINNED_COMMIT"

echo "[3/3] Running unmodified harness/score.py on coldvoice-v3-3arm (1,680 generations)..."
mkdir -p "$WORK_DIR/slop-index/runs/coldvoice-v3-3arm"
cp "$HERE/outputs.jsonl" "$WORK_DIR/slop-index/runs/coldvoice-v3-3arm/outputs.jsonl"
python3 "$WORK_DIR/slop-index/harness/score.py" --run coldvoice-v3-3arm
