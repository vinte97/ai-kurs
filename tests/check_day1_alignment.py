#!/usr/bin/env python3
"""Verify Day 1 against the supplied 31-slide program and exact copy texts."""
import hashlib
import json
import zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
c = json.loads((ROOT / 'content/course.json').read_text())
a = json.loads((ROOT / 'content/day1-alignment.json').read_text())
d = c['days'][0]
prompts = {p['id']: p for p in c['prompts']}
assert len(a['slides']) == 33
assert sum(s['minutes'] for s in a['slides']) == a['mandatoryMinutes'] == 255
covered = [key for section in d['sections'] for key in section['sourceSlides']]
assert sorted(covered) == sorted(s['id'] for s in a['slides'])
assert len(d['promptCatalog']) == 8
ids = [pid for group in d['promptCatalog'] for pid in group['promptIds']]
assert len(ids) == len(set(ids)) == 15
assert [len(g['promptIds']) for g in d['promptCatalog']] == [1, 1, 1, 1, 1, 3, 2, 5]
for pid, digest in a['promptTexts'].items():
    assert hashlib.sha256(prompts[pid]['promptText'].encode()).hexdigest() == digest, pid
assert all(c['exercises'][key]['exampleHidden'] for key in ['refine', 'workday', 'audiences', 'trip', 'd1-critique', 'd1-interview'])
assert [case[1] for case in d['safetyCases']] == ['allow', 'allow', 'ask', 'ask', 'deny', 'deny']
assert len(c['exercises']['reflection']['fieldNames']) == 4
for key in d['exerciseIds']: assert (ROOT / 'qr' / ('task-' + key + '.svg')).is_file(), key
assert [t['title'] for t in c['exercises']['d1-critique']['tabs']] == ['Ситуация', 'Первая версия', 'Критическая проверка', 'Вторая версия']
assert len(c['exercises']['d1-interview']['tabs']) == 4
assert all(c['exercises'][key]['minutes'] == 15 for key in ['d1-critique', 'd1-interview'])
assert [c['exercises'][key]['minutes'] for key in ['refine', 'workday', 'audiences', 'trip']] == [10, 10, 20, 25]
for key in ['workday', 'audiences', 'trip', 'd1-critique', 'd1-interview']:
    assert prompts[c['exercises'][key]['promptId']]['requiredMaterials'] == []
assert 'Мой рабочий день.txt' in c['exercises']['workday']['goal']
for phrase in ['4 взрослых', '80 000', 'Эрмитаж', 'Невский', 'Петропавловскую', 'неизвестны']:
    assert phrase in prompts['d1-trip']['promptText'], phrase
assert '11 ноября' in prompts['d1-letter']['promptText'] and '12 ноября 2026' in prompts['d1-letter']['promptText']
assert 'дату, время' in prompts['d1-refine']['promptText']
assert '6–8' in prompts['d1-interview-1']['promptText']
assert 'два' in prompts['d1-critique-3']['promptText']
text = (ROOT / 'content/files/day1/homework.txt').read_text()
assert text.strip().split('\n\n\n\n') == ['Запрос '+str(i) for i in range(1,6)]
assert 'Ответ' not in text and 'Вывод' not in text
for key in d['materials']:
    path = c['materials'][key]['file']
    assert (ROOT / path).read_bytes() == (ROOT / 'content' / path).read_bytes()
with zipfile.ZipFile(ROOT / 'files/day1/day1-workbook.zip') as archive:
    expected = {Path(c['materials'][key]['file']).name for key in d['materials'] if key != 'd1-pack'}
    assert set(archive.namelist()) == expected
    for name in expected:
        assert archive.read(name) == (ROOT / 'files/day1' / name).read_bytes()
for section in d['sections']:
    for image in section.get('images', []): assert (ROOT / image['src']).is_file()
source = (ROOT / a['source']).resolve()
if source.is_dir():
    for path, digest in a['sourceHashes'].items():
        assert hashlib.sha256((source / path).read_bytes()).hexdigest() == digest, path
for key in ['homework', 'reflection', 'audiences']:
    public = json.dumps(c['exercises'][key], ensure_ascii=False)
    assert '30–40' not in public and 'каждый запрос и ответ' not in public
print('ok: 2.1 timetable, 255 minutes, 4 core + 2 advanced practices, 8 cards, 15 exact copy texts, workbook and ZIP')
