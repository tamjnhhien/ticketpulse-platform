#!/usr/bin/env bash
# Copy the JSON records from the `evidence` branch into evidence/results/.
# A missing branch means nothing has been measured yet; any other git error is fatal.
set -euo pipefail

cd "$(dirname "$0")/.."
rm -rf evidence/results
mkdir -p evidence/results

status=0
git ls-remote --exit-code --heads origin refs/heads/evidence >/dev/null || status=$?
case "$status" in
  0) ;;
  2) echo "evidence branch does not exist yet: every check stays not measured"; exit 0 ;;
  *) echo "cannot read the remote (git exit $status)" >&2; exit "$status" ;;
esac

git fetch --quiet --depth=1 origin refs/heads/evidence
git archive FETCH_HEAD | tar -x -C evidence/results
