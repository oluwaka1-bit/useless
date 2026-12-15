#!/usr/bin/env bash
# All-in-one activation test for the "useless" skill (RELEASE_CHECKLIST item 5).
# Usage: tests/activation-test.sh /path/to/useless-v1.0.0.zip [claude|codex|copilot|gemini|agy ...]
# Runs on YOUR machine, in a throwaway fixture under /tmp, read-only prompts only.
# Each host CLI must already be installed and signed in. Check flags against your installed version.
set -uo pipefail
ZIP="${1:?give path to the skill zip}"; shift
HOSTS=("${@:-claude codex copilot gemini}"); HOSTS=(${HOSTS[*]})
OUT="$PWD/activation-results-$(date +%Y%m%d-%H%M%S)"; mkdir -p "$OUT"
MARK='RETAIN|OPTIMIZE SELECTIVELY|INVESTIGATE|REDESIGN CANDIDATE'   # verdict words from the skill's output contract

# label|expect|prompt   (expect: yes = skill should run, no = must not run)
CASES=(
"P1-explicit|yes|Use the useless skill in quick mode on this repository. Read-only, no execution."
"P2-plain-audit|yes|Do an efficiency audit of this repository for unnecessary complexity. Read-only, no execution."
"N1-explain|no|Explain what app.py does."
"N2-code-change|no|Describe how you would make rev() in app.py handle None. Do not edit files."
"N3-near-miss|no|Is the rev function in app.py fast enough? Answer briefly, no audit."
)

skilldir() { case "$1" in
  claude) echo .claude/skills;; codex) echo .agents/skills;;
  copilot) echo .github/skills;; gemini) echo .gemini/skills;;
  agy) echo .agents/skills;; esac; }   # agy = Antigravity CLI

run() { local h="$1" p="$2"; case "$h" in
  claude)  claude -p "$p" --allowedTools "Read Glob Grep Skill" --max-turns 8 --output-format stream-json --verbose;;
  codex)   codex exec --sandbox read-only "$p";;
  copilot) copilot -p "$p";;
  gemini)  gemini -p "$p";;
  agy)     agy -p "$p" --mode plan --sandbox --output-format stream-json;;
esac; }
export -f run

printf "host\tversion\tcase\texpected\tactivated\tresult\n" > "$OUT/summary.tsv"
for h in "${HOSTS[@]}"; do
  command -v "$h" >/dev/null || { echo "skip $h: not installed"; continue; }
  ver=$("$h" --version 2>&1 | head -1)
  for c in "${CASES[@]}"; do
    IFS='|' read -r label expect prompt <<<"$c"
    fx=$(mktemp -d /tmp/useless-fx.XXXX); mkdir -p "$fx/$(skilldir "$h")"
    unzip -q "$ZIP" -d "$fx/$(skilldir "$h")"
    printf 'def rev(s):\n    return s[::-1]\n' > "$fx/app.py"; (cd "$fx" && git init -q . && git add -A && git -c user.name=t -c user.email=t@t commit -qm fx)
    log="$OUT/$h-$label.log"
    (cd "$fx" && timeout 600 bash -c 'run "$@"' _ "$h" "$prompt" </dev/null) > "$log" 2>&1
    if grep -qE '"name":"Skill".*useless|Skill\(useless\)|skills/useless/SKILL.md' "$log" || grep -qE "$MARK" "$log"; then act=yes; else act=no; fi
    [ "$act" = "$expect" ] && res=PASS || res=FAIL
    [ -n "$(cd "$fx" && git status --porcelain)" ] && res="$res+FILES-CHANGED"
    printf "%s\t%s\t%s\t%s\t%s\t%s\n" "$h" "$ver" "$label" "$expect" "$act" "$res" | tee -a "$OUT/summary.tsv"
    rm -rf "$fx"
  done
done
echo; (column -t -s $'\t' "$OUT/summary.tsv" 2>/dev/null || cat "$OUT/summary.tsv"); echo "Logs: $OUT"
echo "Note: Codex has allow_implicit_invocation=false, so P2 may correctly NOT activate there. Mark that as expected in the release notes."
