#!/usr/bin/env python3
import json, hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1]; a=json.loads((R/'content/day4-alignment.json').read_text()); c=json.loads((R/'content/course.json').read_text()); d=c['days'][3]
assert d['exerciseIds']==list(a['practice_map'].values())
assert [c['exercises'][i]['minutes'] for i in d['exerciseIds']]==a['minutes']
ps={p['id']:p for p in c['prompts'] if p['day']==4}
ordered=[ps[pid]['promptText'] for i in d['exerciseIds'] for pid in [c['exercises'][i]['promptId'],*c['exercises'][i]['extraPromptIds']]]
assert len(ordered)==a['prompt_count']==len(ps)
assert not d['materials'] and all(not p['requiredMaterials'] for p in ps.values())
assert 'Старт-участника' not in (R/'day4.html').read_text()
assert not (R/'content/files/day4').exists() and not (R/'files/day4').exists()
s=(R/a['source_path']).resolve()
if s.exists():
 for name,digest in a['sources'].items(): assert hashlib.sha256((s/name).read_bytes()).hexdigest()==digest,name
 raw=(s/'src/content/day4.ts').read_text(); stages=json.loads(raw.split('export const stages:Record<number,Stage[]>=' )[1].rsplit(';',1)[0]); assert ordered==[x['prompt'] for k in a['practice_map'] for x in stages[k.split('_')[-1]]]
 plan=json.loads((s/'src/content/plan.ts').read_text().split('PlanBlock[]=')[1].rsplit(';',1)[0]); assert sum(x['minutes'] for x in plan)==255; assert sum(x['minutes'] for x in plan if x['id']=='lesson4_12')==15
print('ok: startup day 4; prompts, workbook, no downloads, source alignment and 240+15 minutes')
