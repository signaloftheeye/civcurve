#!/usr/bin/env bash
# One-command rerun. Deterministic (frozen snapshot, fixed seeds, no network).
set -euo pipefail
export PYTHONHASHSEED=0
cd "$(dirname "$0")"
sha256sum -c PREREG.sha256 --quiet 2>/dev/null || echo "note: PREREG.md has amendments after the frozen hash; frozen copy = PREREG.frozen.md"
(cd swap && python3 swap.py > out/swap_stdout.txt)
(cd clustered && python3 clustered.py > out/clustered_stdout.txt)
(cd writer && python3 build_harness.py)
if ls writer/responses/*.json >/dev/null 2>&1; then (cd writer && python3 score.py responses); else echo "Layer W: no writer responses yet (writer/responses empty) - NOT RUN"; fi
find swap/out clustered/out writer/KEY.json writer/batches writer/dossiers -type f | sort | xargs sha256sum > OUTPUT_SHA256SUMS
echo done
