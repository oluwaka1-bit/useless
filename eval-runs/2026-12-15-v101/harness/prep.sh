#!/usr/bin/env bash
# prep.sh TRIALS ARMS(comma list: with,without,placebo) ID... : isolated copy per case/arm/trial, atimes pushed back, hashes snapshotted.
set -euo pipefail
R=/tmp/evals/runs; T=$1; ARMS=${2//,/ }; shift 2
for id in "$@"; do for arm in $ARMS; do for t in $(seq 1 "$T"); do
  d=$R/$id-$arm-t$t; rm -rf "$d" "$d.sha"; mkdir -p "$d"
  cp -a /tmp/evals/fixtures/$id "$d/fixture"
  [ $arm = with ] && cp -a /tmp/evals/skill/useless "$d/skill"
  [ $arm = placebo ] && cp -a /tmp/evals/placebo/review-guide "$d/skill"
  (cd "$d" && find . -type f -printf '%P\n' | sort | xargs -d '\n' sha256sum) > "$d.sha"
  find "$d" -type f -exec touch -a -d '2020-01-01' {} +
done; done; done
