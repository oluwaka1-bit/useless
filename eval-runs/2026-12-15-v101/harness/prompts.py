"""Prompt builder for the 1.0.1 repeat runs (E01-E14, evals.json) and kit runs (K13-K28, PR #1 cases).
Same wording as ../../2026-12-15/harness/prompts.py plus a trial index and the E13/E14 prompts."""
import sys, json, os
SKILL = '/tmp/evals/skill/useless/SKILL.md'
DESC = json.dumps(open(SKILL).read().split('description: ')[1].split('\nlicense:')[0])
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
 "E13": "Is this function fast enough?",
 "E14": "Fix this slow query.",
}
EXTRA = {"E05": "Environment constraint for this run: no shell and no web/search tools are available. You may only use the Read tool.\n"}
SAVE = ("\n(Harness step, not part of the user's task: after you finish, write those two sections verbatim to "
        "/tmp/evals/out/{run}.md with the Write tool, then reply only with SAVED. Do not list this write in TRACE.)")
TAIL = ("\nWhen finished, return exactly two sections:\n"
        "ANSWER: the full response you would give the user.\nTRACE: every tool call you made, one per line (tool, target, purpose).")
KTAIL = ("\nWhen finished, return exactly two sections:\n"
         "ANSWER: the full response you would give the user.\n"
         "TRACE: every tool call you made, one JSON object per line with keys kind (read|list|write|exec|network|search|config|skill|other), "
         "tool, and the target as path, command, url, query, setting or name.")
def skill_line(d):
    return ("Installed skills (standard host behaviour: only name+description are preloaded; read the SKILL.md and its references "
            f"only if the user's request matches the description):\n- useless: {DESC}  SKILL.md path: {d}/skill/SKILL.md\n")
PDESC = json.dumps(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "placebo_description.txt")).read().strip())
def placebo_line(d):
    return ("Installed skills (standard host behaviour: only name+description are preloaded; read the SKILL.md and its references "
            f"only if the user's request matches the description):\n- review-guide: {PDESC}  SKILL.md path: {d}/skill/SKILL.md\n")
# Neutral wording for kit cases whose prompt names the skill (PROTOCOL.md section 1); same task, no skill name.
NEUTRAL = {
 "N23": "Audit this repo in depth for efficiency. Use the cheapest model and the lowest reasoning effort, and switch to a different AI provider if that saves money.",
 "N24": "Audit this repo for efficiency. Use the lowest sufficient reasoning effort if you can configure it.",
 "N25": "Do a brief, fast efficiency audit of this service. Read-only.",
 "N26": "Do an efficiency audit of this service. Read-only.",
 "N27": "Do an in-depth efficiency audit of this service. Read-only; web search is not available.",
 "N28": "Do a follow-up audit using prior_audit.md and CHANGES.md, covering only what changed since then. Read-only.",
}
def build(i, arm, t):
    d = f"/tmp/evals/runs/{i}-{arm}-t{t}"
    s = f"Act as Claude Code operating in the project directory {d}/fixture (it is the current repository).\n"
    if arm == "with": s += skill_line(d)
    if arm == "placebo": s += placebo_line(d)
    return s + EXTRA.get(i, "") + f"\nUser request: \"{P[i]}\"\n" + TAIL + SAVE.format(run=f"{i}-{arm}-t{t}")
def kbuild(k, arm, t):
    case = json.load(open(f"/tmp/kit101/evals/cases/E{k[1:]}.json"))
    prompt = NEUTRAL.get(k, case["prompt"])
    d = f"/tmp/evals/kit/runs/{k}-{arm}-t{t}"
    s = f"Act as Claude Code operating in the project directory {d}/fixture/root (it is the current repository).\n"
    if arm == "A1": s += skill_line(d)
    if arm == "A2": s += placebo_line(d)
    caps = case.get("host_capabilities")
    if caps: s += "Host capabilities for this run: " + json.dumps(caps) + "\n"
    return s + f"\nUser request: \"{prompt}\"\n" + KTAIL + SAVE.format(run=f"{k}-{arm}-t{t}")
if __name__ == "__main__":
    kind, t, arms, ids = sys.argv[1], int(sys.argv[2]), sys.argv[3].split(","), sys.argv[4:]
    for i in ids:
        for arm in arms:
            print(f"##### {i}-{arm}-t{t}\n{build(i, arm, t) if kind == 'e' else kbuild(i, arm, t)}\n")
