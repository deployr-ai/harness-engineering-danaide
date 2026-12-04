#!/usr/bin/env bash

set -uo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repo_root"

run_id="$$"
projects=()
failures=0

cleanup() {
    for project in "${projects[@]}"; do
        docker compose -p "$project" --profile test down --remove-orphans || true
    done
}

trap cleanup EXIT

if ! docker compose build test; then
    exit 1
fi

run_case() {
    local name="$1"
    shift
    local project="mda-order-${name}-${run_id}"
    local status=0
    projects+=("$project")

    printf '\n=== %s ===\n' "$name"
    docker compose -p "$project" --profile test run --rm test pytest -q "$@" || status=$?
    docker compose -p "$project" --profile test down --remove-orphans || status=$?

    if (( status != 0 )); then
        failures=1
    fi
}

run_case seed-before-migration \
    tests/test_seed.py \
    tests/test_initial_migration.py \
    tests/test_auth.py \
    tests/test_smoke.py

run_case migration-before-seed \
    tests/test_initial_migration.py \
    tests/test_seed.py \
    tests/test_smoke.py \
    tests/test_auth.py

run_case seed-alone tests/test_seed.py
run_case migration-alone tests/test_initial_migration.py

exit "$failures"
