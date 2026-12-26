import csv
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

HEADER=['case_id','indicator','report_value','source_a','source_b','unit','source_locator']
VALID={'MATCH','MISMATCH','MISSING','CONFLICT'}

def build(source,output,labels):
    output=Path(output)
    with source.open(newline='',encoding='utf-8') as f:
        r=csv.DictReader(f); assert r.fieldnames==HEADER
        rows=list(r)
    assert len(rows)==4 and {r['case_id'] for r in rows}==set(labels) and all(v in VALID for v in labels.values())
    wb=Workbook();ws=wb.active;ws.title='Evidence Review';ws.append(['Case ID','Indicator','Report value','Source A','Source B','Unit','Source locator','Spark label','Independent check','Disposition','Human review required'])
    results=[]
    for r in rows:
        a,b=r['source_a'],r['source_b'];expected=('MISSING' if not a and not b else 'CONFLICT' if a and b and a!=b else 'MATCH' if r['report_value']==(a or b) else 'MISMATCH')
        model=labels[r['case_id']]; disposition='CONSISTENT_SUPPLIED_EVIDENCE' if expected=='MATCH' and model==expected else 'HOLD_FOR_REVIEW'
        ws.append([r['case_id'],r['indicator'],int(r['report_value']),int(a) if a else None,int(b) if b else None,r['unit'],r['source_locator'],model,expected,disposition,True]);results.append({'case_id':r['case_id'],'spark_label':model,'independent_check':expected,'disposition':disposition,'human_review_required':True})
    for cell in ws[1]:cell.font=Font(bold=True,color='FFFFFF');cell.fill=PatternFill('solid',fgColor='17324D')
    for col,width in zip('ABCDEFGHIJK',[12,31,15,13,13,14,39,17,21,35,24]):ws.column_dimensions[col].width=width
    ws.freeze_panes='A2';ws.auto_filter.ref=ws.dimensions
    for i in range(2,ws.max_row+1):
        ws.cell(i,10).fill=PatternFill('solid',fgColor='FDE9B8' if ws.cell(i,10).value=='HOLD_FOR_REVIEW' else 'D6EAD8')
    ws2=wb.create_sheet('Read me');ws2.append(['Synthetic example, not factual certification. All cases require human review.']);ws2.append(['No source authenticity assessment, no automatic release.']);ws2.column_dimensions['A'].width=90
    wb.save(output)
    return {'output':str(output),'rows':len(rows),'results':results,'agreement':sum(r['spark_label']==r['independent_check'] for r in results),'human_review_required':True,'no_external_calls':True}
