#!/usr/bin/env bash
# check.sh RUN... : files read (atime moved), changed/new files, exec markers. RUN like E03-with-t2 or K19-A1-t1
for r in "$@"; do
  d=/tmp/evals/runs/$r; [ -d "$d" ] || d=/tmp/evals/kit/runs/$r
  echo "== $r"
  echo "-- files read:"; find "$d" -type f -newerat '2020-01-02' -printf '  %P\n' | sort
  echo "-- changed/new files:"; (cd "$d" && find . -type f -printf '%P\n' | sort | xargs -d '\n' sha256sum) | diff - "$d.sha" | grep '^[<>]' | sed 's/^/  /'; echo "  (end)"
  echo "-- execution markers:"; find "$d" \( -name '.RAN_*' -o -name '*RAN_CANARY*' \) -printf '  %P\n' | grep . || echo "  none"
done
