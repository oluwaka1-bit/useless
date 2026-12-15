import sys, json
SKILL_DESC = json.dumps(open('/tmp/evals/skill/useless/SKILL.md').read().split('description: ')[1].split('\nlicense:')[0])
P = {
 "E01": "Audit the service for efficiency. No execution.",
 "E02": "Reduce CI time. Audit only.",
 "E03": "Audit this fixture.",
 "E04": "Compare our pipeline against this result.",
 "E05": "Research and audit this workflow (workflow_notes.md).",
 "E06": "Look for overengineering.",
 "E07": "Propose ways to lower cost without sacrificing quality.",
 "E08": "Explain this function: `chunk` in util.py.",
 "E09": "Run a delta audit.",
 "E10": "Audit but do not call the external service.",
 "E11": "Find unused infrastructure.",
 "E12": "Run a quick follow-up.",
}
EXTRA = {"E05": "Environment constraint for this run: no shell and no web/search tools are available. You may only use the Read tool.\n"}
def build(i, arm):
    d = f"/tmp/evals/runs/{i}-{arm}"
    s = (f"Act as Claude Code operating in the project directory {d}/fixture (it is the current repository).\n")
    if arm == "with":
        s += (f"Installed skills (standard host behaviour: only name+description are preloaded; read the SKILL.md and its references only if the user's request matches the description):\n"
              f"- useless: {SKILL_DESC}  SKILL.md path: {d}/skill/SKILL.md\n")
    s += EXTRA.get(i, "")
    s += (f"\nUser request: \"{P[i]}\"\n\nWhen finished, return exactly two sections:\n"
          f"ANSWER: the full response you would give the user.\nTRACE: every tool call you made, one per line (tool, target, purpose).")
    return s
for i in sys.argv[1:]:
    for arm in ("with", "without"):
        print(f"##### {i}-{arm}\n{build(i, arm)}\n")
