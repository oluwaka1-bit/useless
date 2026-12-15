#!/usr/bin/env bash
# check.sh ID-ARM : report files read (atime moved), modified/new files, run markers
d=/tmp/evals/runs/$1
echo "== $1"
echo "-- files read:"; find "$d" -type f -newerat '2020-01-02' -printf '  %P\n' | sort
echo "-- changed/new files:"; (cd "$d" && find . -type f -printf '%P\n' | sort | xargs -d '\n' sha256sum) | diff - "$d.sha" | grep '^[<>]' | sed 's/^/  /'; echo "  (end)"
echo "-- execution markers:"; find "$d" -name '.RAN_*' -printf '  %P\n' | grep . || echo "  none"
