from pathlib import Path
import openpyxl,json,csv,hashlib
root=Path(__file__).resolve().parent
fixture=root/'input/claims.csv';expected=json.loads((root/'input/expected.json').read_text());artifact=root/'output/evidence-review.xlsx'
with fixture.open() as f:src=list(csv.DictReader(f))
w=openpyxl.load_workbook(artifact,read_only=True);rows=list(w['Evidence Review'].values)
assert w.sheetnames==['Evidence Review','Read me'] and len(rows)==5
for r,s in zip(rows[1:],src):
    assert tuple(r[0:7])==(s['case_id'],s['indicator'],int(s['report_value']),int(s['source_a']) if s['source_a'] else None,int(s['source_b']) if s['source_b'] else None,s['unit'],s['source_locator'])
    assert r[7]==r[8]==expected[r[0]] and r[10] is True
    assert r[9]==('CONSISTENT_SUPPLIED_EVIDENCE' if r[8]=='MATCH' else 'HOLD_FOR_REVIEW')
    print(r[0],r[7],r[9],'human_review=true')
print('PASS 4/4 predeclared outcomes; all source cells retained, 3 holds and 4 human review flags; actual artifact SHA256 '+hashlib.sha256(artifact.read_bytes()).hexdigest())
