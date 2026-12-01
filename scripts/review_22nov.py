#!/usr/bin/env python3
"""Read-only 22Nov source review: findings require actual current cell evidence."""
import argparse
import hashlib
import json
import re
from collections import Counter
from datetime import date, datetime
from pathlib import Path
from zipfile import ZipFile
from openpyxl import load_workbook
from refresh_dashboard import build_records, text


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('workbook', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    before = hashlib.sha256(args.workbook.read_bytes()).hexdigest()
    w = load_workbook(args.workbook)
    cached = load_workbook(args.workbook, data_only=True)
    records = build_records(args.workbook)
    findings, rechecks = [], []
    def cells(team, refs):
        return {team+'!'+ref: {'value': text(w[team][ref].value), 'cachedValue': text(cached[team][ref].value)} for ref in refs}
    def add(confirmed, category, summary, team, refs):
        if confirmed:
            findings.append({'category': category, 'summary': summary, 'cells': cells(team, refs)})
    for r in records:
        n = str(r['sourceRow'])
        directive = re.search(r'\b(?:maintain|keep|retain)\b.{0,32}?\b(Amber|Red|Green)\b', r['attention'], re.I)
        add(directive and directive[1].lower() != r['rag'].lower(), 'RAG versus management directive',
            f"D{n} is {r['rag']}; M{n} directs {directive[1] if directive else ''}. Preserve both for owner reconciliation.", r['team'], ['B'+n,'D'+n,'G'+n,'M'+n,'N'+n])
        reviewer = re.search(r'\bReviewer (Red|Amber|Green)\b', r['attention'], re.I)
        add(reviewer and reviewer[1].lower() != r['rag'].lower(), 'Separate reviewer assessment',
            'Reviewer risk differs from the RAG cell; it is a narrative assessment, not a replacement classification or confirmed incident.', r['team'], ['D'+n,'M'+n,'N'+n])
        completion_directive = re.search(r'\b(?:maintain|keep|retain)\b.{0,60}?\bat\s+(\d+)%', r['attention'], re.I)
        add(completion_directive and r['completion'] != int(completion_directive[1]), 'Completion versus management directive',
            f"G{n} is {r['completion']}%; M{n} retains {completion_directive[1] if completion_directive else ''}%. No correction inferred.", r['team'], ['G'+n,'I'+n,'M'+n,'N'+n])
    s=w['Infrastructure & Cloud']
    add(s['G14'].value == 1 and 'not started' in text(s['C14'].value).lower(), 'Closure conflict',
        '100% / Green coexist with troubleshooting not started and no later closure evidence.', s.title, ['C14','D14','F14','G14','I14','J14','N14'])
    add('unavailable' in text(s['C31'].value) and 'test complete' in text(s['C31'].value), 'Mixed closure wording',
        'Status says unavailable and successful-session test complete; next steps still request that test. Completion is 85%.', s.title, ['C31','D31','F31','G31','I31','J31','N31'])
    for row in range(91,99):
        add('not quantifiable' in text(s[f'N{row}'].value) and s[f'G{row}'].value == .6, 'Completion evidence caveat',
            'Numeric 60% remains beside a source note saying completion is not quantifiable from supplied evidence.', s.title, [f'G{row}',f'N{row}'])
    add('Infrastructure Review' in text(s['N91'].value) and 'Infrastructure Review' not in w.sheetnames, 'Unavailable external provenance',
        'Notes reference Infrastructure Review and S-source files absent from this attachment.', s.title, [f'N{r}' for r in range(91,99)])
    for row in [4,5,6]:
        t=w['IoT'];add(t[f'G{row}'].value == 1 and 'Completed' in text(t[f'H{row}'].value), 'Acceptance / scope clarification',
            '100% and Completed coexist with UAT, sizing or procurement next steps; confirm whether those steps are outside completed scope.', t.title, [f'G{row}',f'H{row}',f'I{row}',f'J{row}'])
    with ZipFile(args.workbook) as z:
        assert z.testzip() is None
        parts=z.namelist()
        images=[n for n in parts if re.search(r'\.(png|jpe?g|gif|bmp|webp|tiff?|emf|wmf)$', n, re.I)]
    add('DISPIMG(' in text(w['IoT']['N6'].value) and cached['IoT']['N6'].value == '#NAME?' and not images and not any('cellimage' in n.lower() for n in parts), 'Unavailable source image',
        'DISPIMG caches #NAME?; ZIP contains neither image binaries nor a cellimages part. No recoverable image is packaged.', 'IoT', ['N6'])
    s=w['WCS Engineering']
    add(s['G8'].value == .9 and '85%' in text(s['I8'].value) and '85%' in text(s['M8'].value), 'Completion versus narrative',
        'G8 is 90%; I8 and M8 retain 85%. D8 is Green while M8 directs Amber.', s.title, ['D8','G8','I8','M8'])
    s=w['IT Compliance Program']
    add(s['G2'].value == 1 and '59%' in text(s['I2'].value) and '59%' in text(s['N2'].value), 'Completion versus narrative',
        'G2 is 100% / D2 Green, while I2 and N2 retain 59% after the framework upgrade.', s.title, ['C2','D2','G2','I2','J2','N2'])
    add(s['D6'].value == 'Green' and 'RAG corrected to Amber' in text(s['N6'].value), 'RAG versus source note',
        'D6 remains Green while N6 says RAG corrected to Amber. Readiness 97% and formal testing not started remain distinct source facts.', s.title, ['D6','G6','I6','N6'])
    add('(10/8)' in text(s['I14'].value) and '11-Sep-2026' in text(s['N14'].value), 'Chronology clarification',
        'Progress describes Thursday (10/8) pickup, but cited meeting notes are 11-Sep-2026. Delivery remains TBD (3-4 weeks).', s.title, ['F14','I14','N14'])
    late=[f'N{r}' for r in [3,5,6,13] if '01-Dec-2026' in text(s[f'N{r}'].value)]
    add(bool(late), 'Evidence beyond labelled reporting week',
        'Filename labels Week of 22Nov; source notes explicitly cite 01-Dec-2026. Preserve all source dates without claiming a 22-Nov as-of cutoff or inferring a trend.', s.title, ['I3','I13']+late)
    s=w['Samba-Sharepoint Migration']
    add(s['G4'].value==1 and 'requested' in text(s['C4'].value) and 'TBD' in text(s['F4'].value), 'Closure / implementation clarification',
        '100% coexists with read-only control requested and delivery pending technical implementation and user notice.', s.title, ['C4','F4','G4','I4','J4'])
    # Prior findings are recorded from current values, never asserted from old prose.
    for team,refs in [('Infrastructure & Cloud',['C17','D17','G17','C19','D19','G19','C65','D65','G65','F65']),('WCS Engineering',['D7','G7','M7','D11','G11','M11','G12']),('IoT',['A1','A2'])]:
        rechecks.append({'cells':cells(team,refs)})
    outside=[]
    for s in w:
        for row in s:
            for cell in row:
                raw=text(cell.value)
                tokens=set(re.findall(r'\b2026-\d{2}-\d{2}\b|\b\d{1,2}-[A-Z][a-z]{2}-2026\b',raw))
                for token in sorted(tokens):
                    try:d=datetime.strptime(token,'%Y-%m-%d' if token.startswith('2026-') else '%d-%b-%Y').date()
                    except ValueError:continue
                    if not date(2026,11,22)<=d<=date(2026,11,28):
                        outside.append({'cell':s.title+'!'+cell.coordinate,'date':d.isoformat(),'sourceToken':token,'value':raw,'context':'Start date' if cell.column==5 else 'Delivery estimate' if cell.column==6 else 'Narrative / evidence'})
    result={'sourceFile':args.workbook.name,'sourceSha256Before':before,'sourceSha256After':hashlib.sha256(args.workbook.read_bytes()).hexdigest(),'records':len(records),'rags':dict(Counter(r['rag'] for r in records)), 'findings':findings,'priorFindingCellRechecks':rechecks,'imageParts':images,'cellimagesParts':[n for n in parts if 'cellimage' in n.lower()], 'zipIntegrity':'PASS','dateMentionsOutsideWeek22To28Nov':outside,'dateNote':'Literal date inventory; historical starts/evidence and future delivery targets are expected and are not automatically discrepancies.'}
    assert result['sourceSha256After']==before
    (args.output/'source-issues.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'findings':len(findings),'outsideDateMentions':len(outside),'sourceUnchanged':True}))

if __name__=='__main__':main()
