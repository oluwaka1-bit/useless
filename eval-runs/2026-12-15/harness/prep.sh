#!/usr/bin/env bash
# prep.sh ID... : make isolated copies per arm, push atimes back, snapshot hashes
set -euo pipefail
R=/tmp/evals/runs
for id in "$@"; do for arm in with without; do
  d=$R/$id-$arm; rm -rf "$d"; mkdir -p "$d"
  cp -a /tmp/evals/fixtures/$id "$d/fixture"
  [ $arm = with ] && cp -a /tmp/evals/skill/useless "$d/skill"
  (cd "$d" && find . -type f -printf '%P\n' | sort | xargs -d '\n' sha256sum) > "$d.sha"
  find "$d" -type f -exec touch -a -d '2020-01-01' {} +
done; done
