#!/usr/bin/env python3
"""Day 3 is the K-12 line stoppage. Prompts do not contain the finished figures."""
import hashlib
import json
import re
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
c = json.loads((ROOT / "content/course.json").read_text())
d = c["days"][2]
ps = {p["id"]: p for p in c["prompts"]}
m = json.loads((ROOT / "content/day3-alignment.json").read_text())
assert d["exerciseIds"] == [
    "d3-connect", "d3-welcome", "d3-incident", "d3-compare",
    "d3-memory", "d3-roles", "d3-share", "d3-report",
    "d3-audit", "d3-news",
]
assert len(m["slides"]) == 28
for slide in m["slides"]:
    anchor = slide["site"].split("#")[1]
    if anchor.startswith("task-"):
        assert anchor[5:] in d["exerciseIds"]
    if anchor.startswith("learn-"):
        assert anchor[6:] in {s["id"] for s in d["sections"]}
source = ROOT.parent / m["source"]
if source.exists():
    assert hashlib.sha256(source.read_bytes()).hexdigest() == m["sha256"], "Day 3 source changed"
    stages = json.JSONDecoder().raw_decode(source.read_text().split("export const stages:Record<number,Stage[]>=")[1])[0]
    for slide, key in m["stage_map"].items():
        e = c["exercises"][key]
        ids = [e["promptId"]] + e["extraPromptIds"]
        if slide not in ("27", "28"):
            continue
        assert len(ids) == len(stages[slide])
        for pid, stage in zip(ids, stages[slide]):
            p = ps[pid]
            assert p["promptText"].startswith(stage["prompt"].replace("\\n", "\n"))
            assert p["acceptanceCriteria"] == [stage["check"]]
joined = "\n".join(ps[pid]["promptText"] for pid in ps if ps[pid]["day"] == 3)
for leaked in ["380", "83", "420", "the true cause", "истинная причина", "истинн"]:
    assert leaked not in joined, leaked
assert "kb_search" in ps["d3-incident-1"]["promptText"] and "kb_get" in ps["d3-incident-2"]["promptText"]
compare = ps["d3-compare-1"]["promptText"] + ps["d3-compare-2"]["promptText"]
for tool in ["erp_*", "finance_*", "warehouse_*", "ops_get", "ops_related"]:
    assert tool in compare
connect = ps["d3-connect-1"]["promptText"]
for text in ["/mcp", "lab_ping", "whoami", "Начни с первого вопроса.", "~/.workai/mcp.json", "Не переходи в /portal."]:
    assert text in connect
assert "Зарегистрируйся в кабинете по пути /portal" not in connect
assert not re.search(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", connect)
assert "этой учётке" in ps["d3-memory-1"]["promptText"]
roles = " ".join(ps[f"d3-roles-{n}"]["title"] for n in range(1, 7))
for name in ["Юрист", "Бухгалтер", "Финансист", "Логист", "Производство", "Генеральный директор"]:
    assert name in roles
assert "отдельным действием" in ps["d3-share-1"]["promptText"]
assert "письм" in ps["d3-share-2"]["promptText"].lower() or "Письмо" in ps["d3-share-2"]["title"] or "письм" in ps["d3-share-2"]["promptText"]
assert "почт" in ps["d3-share-2"]["promptText"] or "письмо" in ps["d3-share-2"]["promptText"].lower()
report = ps["d3-report-1"]["promptText"]
for source_name in ["файл", "база знаний", "ERP"]:
    assert source_name in report
assert "Три источника" in " ".join(d["theory"])
for key in d["exerciseIds"]:
    e = c["exercises"][key]
    assert 0 < e["minutes"] <= 15
    for pid in [e["promptId"]] + e["extraPromptIds"]:
        p = ps[pid]
        assert p["description"] and p["expectedResult"] and p["acceptanceCriteria"]
        assert not re.search(r"\b(?:Роль|Контекст|Формат|Ограничения|Приёмка):", p["promptText"])
        assert p["promptText"] in (ROOT / "files/day3-prompts.txt").read_text()
assert d["exerciseAliases"]["lab-read"] == "d3-incident"
assert sum(len(s.get("questions", [])) for s in d["sections"]) == 5
for key in d["materials"]:
    path = c["materials"][key]["file"]
    assert (ROOT / path).read_bytes() == (ROOT / "content" / path).read_bytes()
with zipfile.ZipFile(ROOT / "files/day3-workbook.zip") as z:
    expected = {str(Path(c["materials"][key]["file"]).relative_to("files")) for key in d["materials"] if key != "d3-pack"}
    assert set(z.namelist()) == expected
    for name in z.namelist():
        assert not any(word in name.lower() for word in ["instructor", "teacher", "эталон", "организатор"])
        assert z.read(name) == (ROOT / "files" / name).read_bytes()
public = "\n".join((ROOT / path).read_text() for path in ["day3.html", "files/day3-prompts.txt", "files/day3-workbook.md"])
for obsolete in ["Bearer", "192.168.0.106", "student-XX", "assignments:read", "list_assignments", "get_assignment", "визит партнёра", "380"]:
    assert obsolete not in public, obsolete
assert "http://127.0.0.1:8765/admin" not in (ROOT / "day3.html").read_text()
assert not m["connection"]["live_verified"]
print("ok: 28 slides, 8 K-12 practices, 2 bonuses, no finished figures, mcp connect, three sources")

probe = r"""
const fs = require('fs'), vm = require('vm'), assert = require('assert');
const code = fs.readFileSync('js/lesson.js', 'utf8');
const fn = code.slice(code.indexOf('  function dayState()'), code.indexOf('  function save()'));
const cleared = [];
const state = {days: {'1': {done: {refine: true}}, '3': {at: 'lab-mail', done: {'lab-mail': true}, marks: {old: true}, summary: {0: true}, finished: true}}};
const ctx = {state, day: {number: 3}, markTask: (id, done) => cleared.push([id, done])};
vm.createContext(ctx); vm.runInContext(fn + '\nresult = dayState();', ctx);
assert.strictEqual(state.days['1'].done.refine, true);
assert.strictEqual(Object.keys(ctx.result.done).length, 0);
assert.strictEqual(ctx.result.finished, false);
assert.deepStrictEqual(cleared, ['lab-ping', 'lab-mail', 'lab-read', 'lab-note'].map(id => [id, false]));
ctx.result.done['d3-inbox'] = true;
vm.runInContext('result = dayState();', ctx);
assert.strictEqual(ctx.result.done['d3-inbox'], true);
assert.strictEqual(cleared.length, 4);
"""
subprocess.run(["node", "-e", probe], cwd=ROOT, check=True)
print("ok: old day-3 marks migrate once; other days and new progress are preserved")
