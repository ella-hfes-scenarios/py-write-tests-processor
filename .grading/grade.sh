#!/bin/bash
set -euo pipefail
NONCE=$(openssl rand -hex 16)
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
WORK_DIR=$(mktemp -d)
trap "rm -rf $WORK_DIR" EXIT

# Copy candidate's tests
cp -r "$PROJECT_DIR/tests/" "$WORK_DIR/tests/" 2>/dev/null || true

# Run against reference implementation
cp -r "$SCRIPT_DIR/reference/src/" "$WORK_DIR/src/"
cd "$WORK_DIR"
REF_RESULT=$(python3 -m pytest tests/ -q --tb=no 2>&1 || true)
REF_PASSED=$(echo "$REF_RESULT" | grep -oP '(\d+) passed' | grep -oP '\d+' || echo "0")
REF_TOTAL=$(echo "$REF_RESULT" | grep -oP '(\d+) (passed|failed|error)' | grep -oP '\d+' | paste -sd+ | bc || echo "0")
if [ "$REF_TOTAL" -eq 0 ]; then
    REF_RATE="0"
else
    REF_RATE=$(echo "scale=2; $REF_PASSED / $REF_TOTAL" | bc)
fi

# Run against buggy variants
MUTATIONS_CAUGHT=0
MUTATIONS_TOTAL=0
MUTATION_RESULTS="["
for buggy_dir in "$SCRIPT_DIR"/buggy-v*/; do
    variant=$(basename "$buggy_dir")
    rm -rf "$WORK_DIR/src/"
    cp -r "$buggy_dir/src/" "$WORK_DIR/src/"
    RESULT=$(cd "$WORK_DIR" && python3 -m pytest tests/ -q --tb=no 2>&1 || true)
    FAILED=$(echo "$RESULT" | grep -oP '(\d+) failed' | grep -oP '\d+' || echo "0")
    if [ "$FAILED" -gt 0 ]; then
        CAUGHT="true"
        MUTATIONS_CAUGHT=$((MUTATIONS_CAUGHT + 1))
    else
        CAUGHT="false"
    fi
    MUTATIONS_TOTAL=$((MUTATIONS_TOTAL + 1))
    MUTATION_RESULTS="$MUTATION_RESULTS{\"variant\":\"$variant\",\"caught\":$CAUGHT},"
done
MUTATION_RESULTS="${MUTATION_RESULTS%,}]"
if [ "$MUTATIONS_TOTAL" -eq 0 ]; then
    MUTATION_SCORE="0"
else
    MUTATION_SCORE=$(echo "scale=2; $MUTATIONS_CAUGHT / $MUTATIONS_TOTAL" | bc)
fi

echo "{\"referencePassRate\":$REF_RATE,\"mutationResults\":$MUTATION_RESULTS,\"mutationsCaught\":$MUTATIONS_CAUGHT,\"mutationsTotal\":$MUTATIONS_TOTAL,\"mutationScore\":$MUTATION_SCORE,\"nonce\":\"$NONCE\"}"
