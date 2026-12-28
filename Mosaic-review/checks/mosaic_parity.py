from collections import Counter
from itertools import product
from tests.mosaic.test_audit_hardening import CASES,_independent_partition_oracle
from evaluation.mosaic.generate import generate_seeded_case,build_heldout_cases
from evaluation.mosaic.native import select_native
from toolshield.mosaic import planner,checker

def independent(c):
    rows=sorted((r for r in c['rows'] if r['prior']==c['audience']['known']),key=lambda r:r['id'])
    k=c['k']
    if len(rows)<k:return ('INFEASIBLE',0,0,None)
    dimensions={'BAND':[('band',)],'NONE':[()],'EITHER':[('band',),('category',)],'BOTH':[('band','category')]}[c['future']['mode']]
    valid=[]
    for n,opts in enumerate(product(*(r['options'] for r in rows)),1):
        cells=[Counter((o['slot'],*(r[d] for d in fields)) for o,r in zip(opts,rows)) for fields in dimensions]
        if min(min(b.values()) for b in cells)>=k:
            penalties=[o['cost'] for o in opts]
            valid.append((sum(penalties),max(penalties),tuple((r['id'],o['slot']) for r,o in zip(rows,opts))))
    return ('READY' if valid else 'INFEASIBLE',n,len(valid),min(valid,default=None))
def sig(d):
    p=d.get('plan')
    return d['outcome'], d['examined'],d['feasible'],(p['total'],p['worst'],tuple((i['id'],i['slot']) for i in p['assignments'])) if p else None
total=examined=errors=0
for label in ['named','DEV_BAND','EVAL_BAND','EVAL_EITHER','EVAL_BOTH','EVAL_NONE']:
    if label=='named':
        cases={**CASES,**build_heldout_cases()}
    else:
        split,mode=label.split('_')
        kw=dict(mode=mode,base_seed=260100 if split=='DEV' else 270100)
        cases={(n,j):generate_seeded_case(n=n,j=j,**kw) for n in [4,6,8,10,12] for j in range(20)}
        if label not in ['DEV_BAND','EVAL_NONE']:cases['stress']=generate_seeded_case(n=12,j=0,force_all_flexible=True,**kw)
    count=passes=0
    for name,c in cases.items():
        ref=independent(c)
        d=planner.select(c)
        if not (sig(d)==sig(select_native(c))==sig(_independent_partition_oracle(c))==ref and checker.verify(c,d)['verdict']=='PASS'):
            print('DIFFERENCE',label,name,ref,sig(d))
            errors+=1
        count+=ref[1]
        passes+=int(ref[0]=='READY')
    print(label,len(cases),count,passes,'ready',flush=True)
    total+=len(cases)
    examined+=count
print(total,examined,errors,'differences')
assert errors==0
