#!/usr/bin/env bash
# Fetch <id>.json evidence files from the root of the `evidence` branch into DEST_DIR.
# - Missing `evidence` branch (git ls-remote exit 2): exit 0 with empty DEST_DIR.
# - Remote/network error (other non-zero exit): exit with that non-zero code.
# - Existing `evidence` branch with zero *.json files at root: fail (exit 1).
#
# Usage: scripts/fetch-evidence.sh [DEST_DIR] [REMOTE]

set -euo pipefail

DEST_DIR="${1:-evidence/results}"
REMOTE="${2:-origin}"

rm -rf "${DEST_DIR}"
mkdir -p "${DEST_DIR}"

status=0
git ls-remote --exit-code --heads "${REMOTE}" refs/heads/evidence >/dev/null || status=$?
case "${status}" in
  0) ;;
  2)
    echo "Branch 'evidence' does not exist yet; continuing with empty ${DEST_DIR}."
    exit 0
    ;;
  *)
    echo "ERROR: failed to query remote '${REMOTE}' for branch 'evidence' (git exit ${status})." >&2
    exit "${status}"
    ;;
esac

tmpdir="$(mktemp -d)"
cleanup() {
  rm -rf "${tmpdir}"
}
trap cleanup EXIT

git -C "${tmpdir}" init --quiet
git -C "${tmpdir}" fetch --quiet --depth=1 "${REMOTE}" refs/heads/evidence
git -C "${tmpdir}" archive FETCH_HEAD | tar -x -C "${DEST_DIR}"

json_count="$(find "${DEST_DIR}" -maxdepth 1 -type f -name '*.json' | wc -l | tr -d ' ')"
if [ "${json_count}" -eq 0 ]; then
  echo "ERROR: branch 'evidence' exists but contains no root <id>.json files." >&2
  exit 1
fi

echo "Fetched ${json_count} evidence JSON file(s) from 'evidence' branch into ${DEST_DIR}."
