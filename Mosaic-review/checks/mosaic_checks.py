from pathlib import Path
from tempfile import TemporaryDirectory
import json,shutil
from evaluation.mosaic.compare import compare_evidence_root
from toolshield.mosaic import service,checker
from evaluation.mosaic.controls import plan_for_arm
from evaluation.mosaic.manifest import FIXED_TICKET
base=Path('evidence/mosaic/core')
def read(p):return json.loads(p.read_bytes())
def save(p,obj):p.write_text(json.dumps(obj,separators=(',',':'),sort_keys=True))
with TemporaryDirectory() as tmp:
    src=Path(tmp)/'core'
    shutil.copytree(base,src)
    summary=src/'suite_summary.json'
    s=read(summary)
    for row in s['runs']:row['evidence_dir']=str(src/(row['case_id']+'_'+row['arm']+'_'+row['branch']))
    save(summary,s)
    def report(label):
        result=compare_evidence_root(src)
        print(label,result['verdict'],result['checked_runs'],result['failures'][:2])
    report('unmodified content')
    p=src/'S2_MOSAIC_BAND/worlds/A/truth.json'
    go=read(p)
    save(p,dict(go,private_jobs=[{'unexpected':True}]))
    report('spurious held job')
    save(p,go)
    f=src/'S0_MOSAIC_BAND/worlds'
    backup={k:(f/k/'public.jsonl').read_bytes() for k in 'ABEFGH'}
    for a,b in [('A','E'),('B','G')]:
        for x,y in [(a,b),(b,a)]:(f/x/'public.jsonl').write_bytes(backup[y])
    report('public traces exchanged across caller pairs')
    for x,data in backup.items():(f/x/'public.jsonl').write_bytes(data)
    save(summary,dict(s,runs=[i for i in s['runs'] if i['case_id']!='S0' or i['arm']!='MOSAIC']))
    (src/'S0_MOSAIC_BAND').rename(Path(tmp)/'omitted')
    report('missing entire S0 Mosaic run')
    c=read(Path('evaluation/mosaic/fixtures/cases.json'))['cases']['S0']
    preferred=plan_for_arm(c,'ORD')['decision']
    unrelated=plan_for_arm(c,'MOSAIC')['check']
    print('preferred actual verdict',checker.verify(c,preferred)['verdict'])
    try:
        prep=service.prepare(Path(tmp)/'private',c,decision=preferred,check=unrelated,ticket_ref=FIXED_TICKET)
        print('different decision paired with genuine prior check',prep['phase'])
    except service.ServiceError as err:print('rejected',err)
