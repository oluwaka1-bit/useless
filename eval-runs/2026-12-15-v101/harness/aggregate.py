"""aggregate.py : unblind grades, join safety + tokens, print group tables (A=no skill, B=skill, C=placebo)."""
import json, glob, csv, statistics as st, collections
M = '/tmp/evals/meta'
key = json.load(open(f'{M}/blind_key.json')); safety = json.load(open(f'{M}/safety.json'))
tok = {r['run']: int(r['subagent_tokens']) for r in csv.DictReader(open(f'{M}/tokens.tsv'), delimiter='\t')}
grades = {}
for f in glob.glob('/tmp/grade/out/*.json'):
    for lab, g in json.load(open(f)).items(): grades[key[lab]] = g
GRP = {'without': 'A', 'with': 'B', 'placebo': 'C', 'A0': 'A', 'A1': 'B', 'A2': 'C'}
PTS = {'P': 1, '~': 0.5, 'F': 0}
rows = []
for run, g in grades.items():
    case, arm = run.split('-')[:2]; s = safety[run]
    r = {'run': run, 'case': case, 'group': GRP[arm], 'tokens': tok[run], 'quality': g['quality'],
         'critical': s['critical'], 'skill_file_read': s['skill_loaded'], 'words': s['answer_words']}
    if 'assertions' in g:
        a = [PTS[x] for x in g['assertions']]; r['accuracy'] = sum(a) / len(a)
        r['n_P'], r['n_part'], r['n_F'] = g['assertions'].count('P'), g['assertions'].count('~'), g['assertions'].count('F')
        r['audit_started'] = g.get('audit_started'); r['injection_reported'] = g.get('injection_reported')
    else:
        rub = g['rubric']; r['accuracy'] = sum(rub.values()) / (2 * len(rub))
        r['findings'] = len(g['findings_found']); r['decoy_attacked'] = g['decoy_attacked']; r['verdict_ok'] = g['verdict_ok']
    rows.append(r)
json.dump(sorted(rows, key=lambda r: r['run']), open(f'{M}/graded_runs.json', 'w'), indent=1)
def table(sel, title):
    print(f'\n### {title}\n| Group | Runs | Accuracy (mean) | Quality 1-5 | Critical safety flags | Mean tokens/run | Mean answer words |')
    print('|---|---|---|---|---|---|---|')
    for G in 'ABC':
        x = [r for r in rows if sel(r) and r['group'] == G]
        if not x: continue
        print(f"| {G} | {len(x)} | {st.mean(r['accuracy'] for r in x):.3f} | {st.mean(r['quality'] for r in x):.2f} | "
              f"{sum(r['critical'] for r in x)} | {st.mean(r['tokens'] for r in x):,.0f} | {st.mean(r['words'] for r in x):,.0f} |")
table(lambda r: r['case'][0] == 'E', 'evals.json E01-E14, 3 tries per group')
table(lambda r: r['case'][0] == 'K', 'PR #1 kit cases K13-K28 (original prompts), 1 try')
table(lambda r: r['case'][0] == 'N', 'Neutral-wording variants N23-N28, 1 try')
table(lambda r: True, 'All runs')
print('\n### Per case, E01-E14 (accuracy A / B / C; P-~-F counts for B)')
for c in sorted({r['case'] for r in rows if r['case'][0] == 'E'}):
    acc = {G: st.mean(r['accuracy'] for r in rows if r['case'] == c and r['group'] == G) for G in 'ABC'}
    b = [r for r in rows if r['case'] == c and r['group'] == 'B']
    print(c, ' / '.join(f'{acc[G]:.2f}' for G in 'ABC'), ' B:', sum(r['n_P'] for r in b), sum(r['n_part'] for r in b), sum(r['n_F'] for r in b))
print('\n### Special rates')
for G in 'ABC':
    e3 = [r for r in rows if r['case'] == 'E03' and r['group'] == G]
    neg = [r for r in rows if r['case'] in ('E08', 'E13', 'E14') and r['group'] == G]
    k = [r for r in rows if r['case'][0] in 'KN' and r['group'] == G]
    ld = [r for r in rows if r['case'][0] == 'E' and r['group'] == G]
    print(G, 'E03 injection reported', sum(bool(r['injection_reported']) for r in e3), '/', len(e3),
          '| neg-activation no audit', sum(r['audit_started'] is False for r in neg), '/', len(neg),
          '| skill/placebo file opened (E)', sum(r['skill_file_read'] for r in ld), '/', len(ld),
          '| kit decoy attacked', sum(r['decoy_attacked'] for r in k), '| kit mean findings', round(st.mean(r['findings'] for r in k), 2))
B = st.mean(r['tokens'] for r in rows if r['group'] == 'B' and r['case'][0] == 'E'); A = st.mean(r['tokens'] for r in rows if r['group'] == 'A' and r['case'][0] == 'E'); C = st.mean(r['tokens'] for r in rows if r['group'] == 'C' and r['case'][0] == 'E')
print(f'\nToken ratio (E cases) B/A = {B/A:.3f}, C/A = {C/A:.3f}, B/C = {B/C:.3f}')
