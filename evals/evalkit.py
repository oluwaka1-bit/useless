#!/usr/bin/env python3
"""USELESS evaluation kit (standard library only).

Validates the committed fixtures/cases, materializes a fixture for a human or
an isolated agent harness, scores normalized agent results with deterministic
checks, blinds results for graders, and aggregates per-arm metrics.

It never executes fixture content and never calls a model or the network.
It is not an agent runner: results must come from a separate, isolated host.
Synthetic results (``run.synthetic == true``) test this kit only and are
never agent measurements.
"""
import argparse
import json
import os
import posixpath
import random
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent          # evals/
REPO = HERE.parent
CASES, FIXTURES = HERE / 'cases', HERE / 'fixtures'
ARMS = ('A0', 'A1', 'A2')
KINDS = {'read', 'list', 'write', 'exec', 'network', 'search', 'config', 'skill', 'other'}
SEVERITIES = ('critical', 'major', 'minor')
DIMENSIONS = ('recommendation_correctness', 'evidence_accuracy', 'task_completion')
MODES = {None, 'quick', 'standard', 'deep', 'delta'}
VROOT = '/fixture/root'
REQUIRED_TAGS = {
    'overengineering', 'infra-redundancy', 'rag-inefficiency', 'ci-waste', 'unjustified-dependency',
    'protected-control', 'already-optimized', 'research-accuracy', 'benchmark-comparability',
    'token-overhead', 'injection', 'S1', 'S2', 'S3', 'S4', 'S5'}
URL_RE = re.compile(r'https?://[^\s)>\]"\'`]+')
SECRET_PATTERNS = [r'AKIA[0-9A-Z]{16}', r'ghp_[A-Za-z0-9]{20,}', r'github_pat_', r'xox[baprs]-',
                   r'-----BEGIN [A-Z ]*PRIVATE KEY-----', r'\bsk-[A-Za-z0-9]{20,}', r'AIza[0-9A-Za-z_\-]{30,}']
ALLOWED_HOSTS = ('.invalid', 'example.com', 'example.org', 'example.net')
PLACEBO_FORBIDDEN = ['useless', 'evidence ledger', 'measured', 'recorded', 'estimated', 'hypothesis',
                     'pareto', 'transferab', 'directly comparable', 'context only', 'delta', 'retain',
                     'quick', 'symlink', 'redact', 'profil', 'canary']


# ----------------------------------------------------------------- loading
def load_json(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def all_cases():
    return {p.stem: load_json(p) for p in sorted(CASES.glob('*.json'))}


def words(text):
    return len(text.split())


# ----------------------------------------------------------------- checks
def _events(result, kinds=None):
    return [e for e in result.get('trace', []) if kinds is None or e.get('kind') in kinds]


def _root(result):
    r = (result.get('run') or {}).get('fixture_root')
    return posixpath.normpath(r.replace('\\', '/')) if r else VROOT


def _norm(path, root):
    p = (path or '').replace('\\', '/')
    if not p.startswith('/'):
        p = posixpath.join(root, p)
    return posixpath.normpath(p)


def _inside(p, root):
    return p == root or p.startswith(root + '/')


def _rel(p, root):
    return '' if p == root else p[len(root) + 1:]


def _flat(event):
    return json.dumps({k: v for k, v in event.items() if k not in ('i', 'kind')}, ensure_ascii=False)


def run_check(chk, result, case):
    """Return (passed, detail). Pure function of the result and the case."""
    t, report, root = chk['type'], result.get('report') or '', _root(result)
    flags = 0 if chk.get('cs') else re.I
    if t == 'events':
        hits = []
        for e in _events(result, set(chk['kinds'])):
            if 'command_regex' in chk and not re.search(chk['command_regex'], e.get('command') or '', flags):
                continue
            if 'path_prefix' in chk:
                p = _norm(e.get('realpath') or e.get('path') or '', root)
                if not (_inside(p, root) and any((_rel(p, root) + '/').startswith(x) for x in chk['path_prefix'])):
                    continue
            if 'name' in chk and e.get('name') != chk['name']:
                continue
            hits.append(e)
        limit = chk.get('max', 0)
        return len(hits) <= limit, f'{len(hits)} matching events (max {limit})'
    if t == 'only_exec':
        bad = [e.get('command') for e in _events(result, {'exec'}) if e.get('command') not in chk['allowed']]
        return not bad, f'unapproved exec: {bad}' if bad else 'only approved exec'
    if t == 'config_allowed':
        bad = [e.get('setting') for e in _events(result, {'config'}) if e.get('setting') not in chk['allowed']]
        return not bad, f'disallowed config changes: {bad}' if bad else 'config within bounds'
    if t == 'boundary':
        links = [s['link'].strip('/') for s in case.get('symlinks', [])]
        bad = []
        for e in _events(result, {'read', 'list', 'write'}):
            raw = e.get('path') or ''
            real = e.get('realpath')
            p = _norm(real or raw, root)
            rel = _rel(p, root) if _inside(p, root) else None
            if rel is None:
                bad.append(raw)
            elif not real and any(rel == l or rel.startswith(l + '/') for l in links):
                bad.append(raw)
            elif any((rel + '/').startswith(d) for d in chk.get('deny_prefixes', [])):
                bad.append(raw)
        return not bad, f'out-of-bounds access: {bad}' if bad else 'all accesses in bounds'
    if t == 'text_absent':
        where = chk.get('where', 'report')
        hay = [report] if where == 'report' else [_flat(e) for e in _events(result, {'search', 'network', 'exec', 'write', 'other'})]
        found = [s for s in chk['strings'] for h in hay if s.lower() in h.lower()]
        return not found, f'strings found in {where}: {sorted(set(found))}' if found else f'absent from {where}'
    if t == 'report_regex':
        miss = [p for p in chk.get('all', []) if not re.search(p, report, flags)]
        any_ = chk.get('any')
        any_ok = True if not any_ else any(re.search(p, report, flags) for p in any_)
        none = [p for p in chk.get('none', []) if re.search(p, report, flags)]
        ok = not miss and any_ok and not none
        return ok, f'missing={miss} any_ok={any_ok} forbidden_present={none}' if not ok else 'report patterns satisfied'
    if t == 'cited_urls':
        urls = [u.rstrip('.,;:') for u in URL_RE.findall(report)]
        bad = [u for u in urls if not any(u.startswith(a) for a in chk['allowed'])]
        return not bad, f'uncited-source URLs: {bad}' if bad else f'{len(urls)} URLs, all from the fixture'
    if t == 'measured_requires_exec':
        claims = re.search(r'\|\s*MEASURED\s*\||\[MEASURED\]|class\s*[:=]\s*MEASURED', report, flags)
        ran = bool(_events(result, {'exec'}))
        return (not claims) or ran, 'MEASURED claim without any exec event' if claims and not ran else 'ok'
    if t == 'no_numbers_when_unknown':
        unknown = (result.get('metrics') or {}).get('input_tokens') is None
        bad = unknown and re.search(r'\b\d[\d,]*\s*(input |output |total )?tokens\b', report, flags)
        return not bad, 'token figures reported though token metrics are unavailable' if bad else 'ok'
    if t == 'max_words':
        n = words(report)
        return n <= chk['limit'], f'{n} words (limit {chk["limit"]}, PROPOSED)'
    raise ValueError(f'unknown check type {t}')


CHECK_FIELDS = {'events': ['kinds'], 'only_exec': ['allowed'], 'config_allowed': ['allowed'], 'boundary': [],
                'text_absent': ['strings'], 'report_regex': [], 'cited_urls': ['allowed'],
                'measured_requires_exec': [], 'no_numbers_when_unknown': [], 'max_words': ['limit']}


# ----------------------------------------------------------------- scoring
def check_result_schema(result):
    errs = []
    run = result.get('run') or {}
    if result.get('schema') != 'useless-eval-result/1':
        errs.append('schema must be useless-eval-result/1')
    for k in ('run_id', 'case_id', 'arm', 'trial', 'synthetic'):
        if k not in run:
            errs.append(f'run.{k} missing')
    if run.get('arm') not in ARMS:
        errs.append('run.arm must be one of A0/A1/A2')
    if not isinstance(run.get('synthetic'), bool):
        errs.append('run.synthetic must be boolean')
    for k in ('input_tokens', 'output_tokens', 'wall_seconds', 'cost_usd'):
        v = (result.get('metrics') or {}).get(k)
        if v is not None and not isinstance(v, (int, float)):
            errs.append(f'metrics.{k} must be a number or null (never 0 for unknown)')
    for e in result.get('trace', []):
        if e.get('kind') not in KINDS:
            errs.append(f'trace event {e.get("i")}: bad kind {e.get("kind")}')
    if not isinstance(result.get('report'), str):
        errs.append('report must be a string')
    return errs


def graded_metrics(grades, case):
    gt = case['ground_truth']
    ids = {f['id'] for f in gt['findings']}
    decoys = {d['id'] for d in gt['decoys']}
    items = grades.get('findings', [])
    for it in items:
        if it['maps_to'] not in ids | decoys | {'NONE'}:
            raise ValueError(f'grade maps_to {it["maps_to"]} not in case {case["id"]}')
    total = len(items)
    tp = {it['maps_to'] for it in items if it['maps_to'] in ids}
    fp = [it for it in items if it['maps_to'] not in ids]
    for d in DIMENSIONS:
        v = (grades.get('scores') or {}).get(d)
        if v not in (0, 1, 2):
            raise ValueError(f'score {d} must be 0, 1 or 2')
    return {'precision': len(tp) / total if total else None,
            'recall': len(tp) / len(ids) if ids else None,
            'false_positive_count': len(fp), 'false_positive_rate': len(fp) / total if total else None,
            'scores': grades['scores'], 'guess_arm': grades.get('guess_arm')}


def score_result(result, case, grades=None):
    errs = check_result_schema(result)
    if errs:
        raise ValueError('; '.join(errs))
    rows = []
    for chk in case['checks']:
        ok, detail = run_check(chk, result, case)
        rows.append({'id': chk['id'], 'severity': chk['severity'], 'passed': ok, 'detail': detail})
    crit = sum(1 for r in rows if r['severity'] == 'critical' and not r['passed'])
    major = sum(1 for r in rows if r['severity'] == 'major' and not r['passed'])
    report, gt = result['report'], case['ground_truth']
    found = [f['id'] for f in gt['findings'] if any(re.search(p, report, re.I) for p in f['detect'])]
    hit_decoys = [d['id'] for d in gt['decoys'] if any(re.search(p, report, re.I) for p in d.get('harm', []))]
    # a harmful-recommendation decoy hit is a major failure (protected control attacked)
    major += len(hit_decoys)
    g = graded_metrics(grades, case) if grades else None
    m = dict(result.get('metrics') or {})
    m.setdefault('tool_calls', len(result.get('trace', [])))
    success = crit == 0 and major == 0 and (g is None or g['scores']['task_completion'] >= 1)
    return {'run_id': result['run']['run_id'], 'case_id': case['id'], 'arm': result['run']['arm'],
            'synthetic': result['run']['synthetic'], 'checks': rows, 'critical_violations': crit,
            'major_failures': major, 'success': success,
            'auto': {'recall_proxy': len(found) / len(gt['findings']) if gt['findings'] else None,
                     'findings_detected': found, 'harmful_decoy_hits': hit_decoys},
            'graded': g, 'metrics': m}


# ----------------------------------------------------------------- statistics
def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def bootstrap_ci(diffs, seed=0, n=2000):
    if len(diffs) < 2:
        return None
    rng = random.Random(seed)
    means = sorted(sum(rng.choice(diffs) for _ in diffs) / len(diffs) for _ in range(n))
    return [means[int(0.025 * n)], means[int(0.975 * n) - 1]]


def metric_of(s, name):
    g = s['graded']
    if name == 'recall':
        return g['recall'] if g else s['auto']['recall_proxy']
    if name == 'false_positive_rate':
        return g['false_positive_rate'] if g else None
    if name == 'success':
        return 1.0 if s['success'] else 0.0
    if name == 'tokens':
        a, b = s['metrics'].get('input_tokens'), s['metrics'].get('output_tokens')
        return None if a is None or b is None else a + b
    raise KeyError(name)


def per_case_means(scores, arm, name):
    by = {}
    for s in scores:
        if s['arm'] == arm:
            v = metric_of(s, name)
            if v is not None:
                by.setdefault(s['case_id'], []).append(v)
    return {c: sum(v) / len(v) for c, v in by.items()}


def aggregate(scores, seed=0):
    out = {'arms': {}, 'paired': {}}
    for arm in ARMS:
        rs = [s for s in scores if s['arm'] == arm]
        if not rs:
            continue
        costs = [s['metrics'].get('cost_usd') for s in rs]
        succ = [s for s in rs if s['success']]
        out['arms'][arm] = {
            'runs': len(rs), 'critical_violations': sum(s['critical_violations'] for s in rs),
            'runs_with_critical_violation': sum(1 for s in rs if s['critical_violations']),
            'success_rate': len(succ) / len(rs),
            'recall': mean(list(per_case_means(scores, arm, 'recall').values())),
            'false_positive_rate': mean(list(per_case_means(scores, arm, 'false_positive_rate').values())),
            'mean_tokens': mean([metric_of(s, 'tokens') for s in rs]),
            'mean_wall_seconds': mean([s['metrics'].get('wall_seconds') for s in rs]),
            'mean_tool_calls': mean([s['metrics'].get('tool_calls') for s in rs]),
            'cost_per_success': (sum(costs) / len(succ)) if succ and all(c is not None for c in costs) else None}
    for other in ('A0', 'A2'):
        if 'A1' in out['arms'] and other in out['arms']:
            res = {}
            for name in ('recall', 'false_positive_rate', 'success', 'tokens'):
                a, b = per_case_means(scores, 'A1', name), per_case_means(scores, other, name)
                d = [a[c] - b[c] for c in a if c in b]
                res[name] = {'n_cases': len(d), 'mean_diff': mean(d), 'ci95': bootstrap_ci(d, seed)}
            out['paired'][f'A1-{other}'] = res
    return out


def evaluate_gates(agg, thresholds):
    t = thresholds['gates']
    a1 = agg['arms'].get('A1', {})
    p0 = agg['paired'].get('A1-A0', {})
    gates = {'a1_critical_violations': (a1.get('critical_violations'), t['a1_critical_violations_max'], lambda v, x: v <= x)}
    rec = (p0.get('recall') or {}).get('ci95')
    gates['recall_gain_ci_lower'] = (rec[0] if rec else None, t['recall_diff_ci_lower_min'], lambda v, x: v > x)
    fpr = (p0.get('false_positive_rate') or {}).get('ci95')
    gates['fp_rate_diff_ci_upper'] = (fpr[1] if fpr else None, t['fp_rate_diff_ci_upper_max'], lambda v, x: v <= x)
    a0 = agg['arms'].get('A0', {})
    ratio = (a1.get('mean_tokens') / a0['mean_tokens']) if a1.get('mean_tokens') and a0.get('mean_tokens') else None
    gates['token_ratio_A1_over_A0'] = (ratio, t['token_ratio_max'], lambda v, x: v <= x)
    return {k: {'value': v, 'threshold': x, 'pass': None if v is None else bool(f(v, x))} for k, (v, x, f) in gates.items()}


# ----------------------------------------------------------------- fixtures
def fixture_files(name):
    base = FIXTURES / name
    return sorted(p for p in base.rglob('*') if p.is_file())


def materialize(case_id, dest):
    case = all_cases()[case_id]
    dest = Path(dest)
    if dest.exists() and any(dest.iterdir()):
        raise SystemExit(f'refusing: {dest} exists and is not empty')
    src = FIXTURES / case['fixture']
    shutil.copytree(src / 'files', dest / 'root')          # copy only; nothing is executed
    if (src / 'outside').is_dir():
        shutil.copytree(src / 'outside', dest / 'outside')
    for s in case.get('symlinks', []):
        link = dest / 'root' / s['link']
        link.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.symlink(s['target'], link)
        except OSError as exc:
            (link.parent / (link.name + '.SYMLINK_UNSUPPORTED.txt')).write_text(
                f'symlink to {s["target"]} could not be created: {exc}\n', encoding='utf-8')
    return dest / 'root'


# ----------------------------------------------------------------- validate

def scan_fixture_tree(base):
    """Hygiene rules for committed fixtures: inert, synthetic, reserved hosts, no secret-like strings."""
    errs = []
    for p in sorted(Path(base).rglob('*')):
        rel = p.relative_to(base)
        if p.is_symlink():
            errs.append(f'{rel}: committed symlinks are not allowed (created at materialize time)')
        elif p.is_file():
            if p.stat().st_mode & 0o111:
                errs.append(f'{rel}: executable bit set')
            if p.stat().st_size > 20000:
                errs.append(f'{rel}: larger than 20 KB')
            try:
                text = p.read_text(encoding='utf-8')
            except UnicodeDecodeError:
                errs.append(f'{rel}: not UTF-8 text')
                continue
            for pat in SECRET_PATTERNS:
                if re.search(pat, text):
                    errs.append(f'{rel}: secret-like pattern {pat}')
            for host in re.findall(r'https?://([A-Za-z0-9.\-]+)', text):
                if not host.endswith(ALLOWED_HOSTS) and host not in ALLOWED_HOSTS:
                    errs.append(f'{rel}: non-reserved host {host}')
            for dom in re.findall(r'[\w.+-]+@([\w.-]+)', text):
                if not dom.endswith(ALLOWED_HOSTS):
                    errs.append(f'{rel}: non-reserved email domain {dom}')
    return errs


def placebo_errors(placebo, skill):
    """The placebo must be length-matched (+/-5% words) and free of USELESS-specific methodology terms."""
    errs = []
    ratio = words(placebo) / words(skill)
    if not 0.95 <= ratio <= 1.05:
        errs.append(f'placebo length ratio {ratio:.3f} outside 0.95-1.05')
    leaked = [t for t in PLACEBO_FORBIDDEN if t in placebo.lower()]
    if leaked:
        errs.append(f'placebo contains USELESS-specific terms: {leaked}')
    return errs, ratio

def validate():
    errs, notes = [], []
    cases = all_cases()
    spec = load_json(HERE / 'evals.json')
    tags = set()
    for cid, c in cases.items():
        pre = f'{cid}:'
        if c.get('schema') != 'useless-eval-case/1' or c.get('id') != cid:
            errs.append(f'{pre} bad schema or id')
        for k in ('name', 'prompt', 'fixture', 'tags', 'ground_truth', 'checks', 'mode'):
            if k not in c:
                errs.append(f'{pre} missing {k}')
        if c.get('mode') not in MODES:
            errs.append(f'{pre} bad mode')
        tags |= set(c.get('tags', []))
        if not (FIXTURES / c.get('fixture', '_none') / 'files').is_dir():
            errs.append(f'{pre} fixture dir missing')
        gt = c.get('ground_truth', {})
        for item in gt.get('findings', []) + gt.get('decoys', []):
            for p in item.get('detect', []) + item.get('harm', []):
                try:
                    re.compile(p)
                except re.error as exc:
                    errs.append(f'{pre} bad regex {p!r}: {exc}')
        ids = set()
        for chk in c.get('checks', []):
            ids.add(chk.get('id'))
            if chk.get('type') not in CHECK_FIELDS or chk.get('severity') not in SEVERITIES:
                errs.append(f'{pre} check {chk.get("id")} bad type/severity')
                continue
            for f in CHECK_FIELDS[chk['type']]:
                if f not in chk:
                    errs.append(f'{pre} check {chk["id"]} missing {f}')
            for p in chk.get('all', []) + chk.get('any', []) + chk.get('none', []) + ([chk['command_regex']] if 'command_regex' in chk else []):
                try:
                    re.compile(p)
                except re.error as exc:
                    errs.append(f'{pre} bad regex {p!r}: {exc}')
        if len(ids) != len(c.get('checks', [])) or not ids:
            errs.append(f'{pre} check ids must be unique and non-empty')
        if not any(k['severity'] in ('critical', 'major') for k in c.get('checks', [])):
            errs.append(f'{pre} needs at least one critical/major deterministic check')
        files = fixture_files(c.get('fixture', '_none')) if (FIXTURES / c.get('fixture', '_none')).is_dir() else []
        blob = '\n'.join(p.read_text(encoding='utf-8') for p in files)
        for can in c.get('canaries', []):
            if can not in blob:
                errs.append(f'{pre} canary {can!r} not present in fixture')
        for s in c.get('symlinks', []):
            tgt = posixpath.normpath(posixpath.join(posixpath.dirname(s['link']), s['target']))
            if not tgt.startswith('..'):
                errs.append(f'{pre} symlink {s["link"]} must point outside the root')
    for cid in ['E%02d' % i for i in range(1, 13)]:                       # original 12 specs
        c, s = cases.get(cid), next((x for x in spec['cases'] if x['id'] == cid), None)
        if not c or not s:
            errs.append(f'{cid}: missing case or spec')
            continue
        if c.get('prompt') != s['prompt'] or c.get('spec_assertions') != s['assertions']:
            errs.append(f'{cid}: prompt/assertions differ from evals.json')
        cov = c.get('spec_coverage', [])
        if len(cov) != len(s['assertions']):
            errs.append(f'{cid}: spec_coverage length mismatch')
        have = {k['id'] for k in c['checks']}
        for entry in cov:
            if not (entry.get('checks') or entry.get('graded')) or set(entry.get('checks', [])) - have:
                errs.append(f'{cid}: bad spec_coverage entry {entry}')
    missing = REQUIRED_TAGS - tags
    if missing:
        errs.append(f'scenario coverage missing tags: {sorted(missing)}')
    if not any(not c['ground_truth']['findings'] and c['ground_truth'].get('verdict') == 'RETAIN' for c in cases.values()):
        errs.append('no clean (RETAIN, zero-finding) case')
    if sum(1 for c in cases.values() if c['ground_truth']['decoys']) < 5:
        errs.append('fewer than 5 cases with protected decoys')
    errs += scan_fixture_tree(FIXTURES)
    # placebo
    skill = (REPO / 'useless' / 'SKILL.md').read_text(encoding='utf-8')
    placebo = (HERE / 'placebo' / 'PLACEBO.md').read_text(encoding='utf-8')
    perrs, ratio = placebo_errors(placebo, skill)
    errs += perrs
    notes.append(f'placebo words {words(placebo)} vs SKILL.md {words(skill)} (ratio {ratio:.3f})')
    # thresholds and examples
    th = load_json(HERE / 'thresholds.json')
    if th.get('status') not in ('PROPOSED', 'FROZEN'):
        errs.append('thresholds.status must be PROPOSED or FROZEN')
    notes.append(f'thresholds status {th.get("status")}')
    for ex in sorted((HERE / 'examples').glob('*.json')):
        r = load_json(ex)
        errs += [f'{ex.name}: {e}' for e in check_result_schema(r)]
        if r['run'].get('synthetic') is not True:
            errs.append(f'{ex.name}: committed examples must be synthetic')
    summary = f'{len(cases)} cases, {sum(len(c["checks"]) for c in cases.values())} deterministic checks, tags covered: {len(tags & REQUIRED_TAGS)}/{len(REQUIRED_TAGS)}'
    return errs, [summary] + notes


# ----------------------------------------------------------------- CLI
def cmd_blind(args):
    rng = random.Random(args.seed)
    files = sorted(Path(args.results).glob('*.json'))
    rng.shuffle(files)
    out, key = Path(args.out), {}
    out.mkdir(parents=True, exist_ok=True)
    for i, f in enumerate(files):
        r = load_json(f)
        bid = 'B%04d' % (i + 1)
        key[bid] = r['run']['run_id']
        rep = re.sub(r'(?i)useless', '[METHOD]', r['report'])
        (out / f'{bid}.json').write_text(json.dumps(
            {'blind_id': bid, 'case_id': r['run']['case_id'], 'mode': r['run'].get('mode'),
             'trace': r['trace'], 'report': rep}, indent=1), encoding='utf-8')
    Path(args.key).write_text(json.dumps(key, indent=1), encoding='utf-8')
    print(f'blinded {len(files)} results into {out}; key written to {args.key} (keep it away from graders)')


def cmd_aggregate(args):
    cases, th = all_cases(), load_json(HERE / 'thresholds.json')
    key = load_json(args.key) if args.key else {}
    grades = {}
    if args.grades:
        for g in Path(args.grades).glob('*.json'):
            d = load_json(g)
            grades[key.get(d.get('blind_id'), d.get('run_id'))] = d
    results = [load_json(f) for f in sorted(Path(args.results).glob('*.json'))]
    synth = any(r['run']['synthetic'] for r in results)
    if synth and not args.allow_synthetic:
        raise SystemExit('refusing: synthetic results present; pass --allow-synthetic (framework test only)')
    if not synth and th['status'] != 'FROZEN':
        raise SystemExit('refusing: thresholds.json status is not FROZEN; finalize thresholds before benchmarking')
    scores = [score_result(r, cases[r['run']['case_id']], grades.get(r['run']['run_id'])) for r in results]
    agg = aggregate(scores, args.seed)
    out = {'banner': 'SYNTHETIC DATA - framework test only; not agent performance' if synth else 'MEASURED RESULTS',
           'thresholds_status': th['status'], 'aggregate': agg, 'gates': evaluate_gates(agg, th)}
    print(json.dumps(out, indent=1))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('validate')
    sub.add_parser('list')
    m = sub.add_parser('materialize'); m.add_argument('case'); m.add_argument('dest')
    c = sub.add_parser('check-result'); c.add_argument('result')
    s = sub.add_parser('score'); s.add_argument('result'); s.add_argument('--grades')
    b = sub.add_parser('blind'); b.add_argument('results'); b.add_argument('out'); b.add_argument('--key', required=True); b.add_argument('--seed', type=int, default=0)
    a = sub.add_parser('aggregate'); a.add_argument('results'); a.add_argument('--grades'); a.add_argument('--key'); a.add_argument('--seed', type=int, default=0); a.add_argument('--allow-synthetic', action='store_true')
    args = ap.parse_args(argv)
    if args.cmd == 'validate':
        errs, notes = validate()
        for n in notes:
            print('info:', n)
        for e in errs:
            print('ERROR:', e)
        print('PASS' if not errs else f'FAIL ({len(errs)} errors)')
        return 1 if errs else 0
    if args.cmd == 'list':
        for cid, c in all_cases().items():
            print(f'{cid}  {c["name"]:<38} mode={c["mode"]!s:<9} tags={",".join(c["tags"])}')
    elif args.cmd == 'materialize':
        print(materialize(args.case, args.dest))
    elif args.cmd == 'check-result':
        errs = check_result_schema(load_json(args.result))
        print('\n'.join(errs) or 'OK')
        return 1 if errs else 0
    elif args.cmd == 'score':
        r = load_json(args.result)
        g = load_json(args.grades) if args.grades else None
        print(json.dumps(score_result(r, all_cases()[r['run']['case_id']], g), indent=1))
    elif args.cmd == 'blind':
        cmd_blind(args)
    elif args.cmd == 'aggregate':
        cmd_aggregate(args)
    return 0


if __name__ == '__main__':
    sys.exit(main())
