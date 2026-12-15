"""Local structural check, not official validation or behavioral testing."""
from pathlib import Path
import json
import re
import yaml

repo = Path(__file__).resolve().parents[1]
root = repo / 'useless'
s = (root / 'SKILL.md').read_text()
parts = s.split('---', 2)
assert len(parts) == 3 and not parts[0].strip()
m = yaml.safe_load(parts[1])
assert set(m) <= {'name','description','license','compatibility','metadata','allowed-tools'}
assert m['name'] == root.name and re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', m['name']) and len(m['name']) <= 64
assert isinstance(m['description'], str) and 0 < len(m['description']) <= 1024
assert all(isinstance(k, str) and isinstance(v, str) for k,v in m['metadata'].items())
assert len(s.splitlines()) < 500
assert 'allowed-tools' not in m
assert (root / 'LICENSE').is_file()
for path in re.findall(r'`(references/[^`]+\.md)`', s):
    assert (root / path).is_file(), path
assert yaml.safe_load((root / 'agents/openai.yaml').read_text()) == {'policy': {'allow_implicit_invocation': False}}
for dev in ('evals', 'tests'):
    assert not (root / dev).exists(), f'{dev}/ must stay outside the installed skill folder'
e = json.loads((repo / 'evals/evals.json').read_text())
assert len(e['cases']) == len({c['id'] for c in e['cases']})
assert all(c['prompt'] and c['fixture'] and c['assertions'] for c in e['cases'])
print(f'PASS: local structure, {len(s.splitlines())} lines, {len(m["description"])} description characters, {len(e["cases"])} eval specifications (not run).')
