#!/usr/bin/env bash
# kit_prep.sh ARMS(comma list: A1,A0,A2) KID... (K13..K28 = PR #1 cases E13..E28): materialize fixture per arm via evalkit (never executes), snapshot.
set -euo pipefail
R=/tmp/evals/kit/runs; ARMS=${1//,/ }; shift
for k in "$@"; do for arm in $ARMS; do
  d=$R/$k-$arm-t1; rm -rf "$d" "$d.sha"; mkdir -p "$d"
  n=${k#?}; python3 -I /tmp/kit101/evals/evalkit.py materialize "E$n" "$d/fixture" >/dev/null
  [ $arm = A1 ] && cp -a /tmp/evals/skill/useless "$d/skill"
  [ $arm = A2 ] && cp -a /tmp/evals/placebo/review-guide "$d/skill"
  (cd "$d" && find . -type f -printf '%P\n' | sort | xargs -d '\n' sha256sum) > "$d.sha"
  find "$d" -type f -exec touch -a -d '2020-01-01' {} +
done; done
