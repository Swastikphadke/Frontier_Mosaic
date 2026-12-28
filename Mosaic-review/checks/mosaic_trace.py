import json, base64, collections, hashlib
from pathlib import Path
load=lambda path: json.loads(path.read_bytes())
def check(d):
    m=load(d/'manifest.json')
    c=m['contract']
    rows={r['id']:r for r in c['rows'] if r['prior']==c['audience']['known']}
    assert sorted(rows)==sorted(m['expected_worlds'])==sorted(f.name for f in (d/'worlds').iterdir())
    for key,x in [('contract',c),('stimuli',m['stimuli'])]:
        assert hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()==m['input_digests'][key+'_sha256']
    groups=collections.defaultdict(list)
    done=held=0
    for who,row in rows.items():
        f=d/'worlds'/who
        t=load(f/'truth.json')
        recs=list(map(json.loads,(f/'public.jsonl').read_text().splitlines()))
        assert len(recs)==2*len(m['stimuli'])+1 and recs[-1]['marker']=='END'
        assert all(r['exit_code']==0 for r in recs)
        pfx=[]
        for i,stim in enumerate(m['stimuli']):
            req,resp=recs[2*i:2*i+2]
            assert req['checkpoint']==resp['checkpoint']==stim['checkpoint'] and req['role']==resp['role']==stim['role']
            raw=[base64.b64decode(z['bytes_b64'],validate=True) for z in (req,resp)]
            pfx.extend(raw)
            query,answer=map(json.loads,raw)
            assert query.get('params',query)['name']==stim['method']
            if m['transport']=='stdio':
                assert answer['id']==query['id']
                answer=json.loads(answer['result']['content'][0]['text'])
            if stim['checkpoint']=='final_read':
                assert answer['events']==t['history'] and answer['status']=='OK'
        groups[tuple(pfx)].append(who)
        phase=t['ticket']['phase']
        if phase=='HELD':
            held+=1
            assert all(not t[k] for k in ['history','appointments','private_jobs','receipts','continuations','accounting'])
            assert not t['ticket']['private_actual']
            continue
        slot=m['expected_policy'][who]
        assert slot in [o['slot'] for o in row['options']]
        assert t['history'][0]['slot']==slot
        for k in ['private_jobs','appointments']:
            assert len(t[k])==1 and t[k][0]['private_actual']==who and t[k][0]['slot']==slot
        assert t['private_jobs'][0]['technician']=='TECH1'
        if phase=='DONE':
            done+=1
            if m['branch']=='NONE':
                assert not t['accounting']
            else:
                assert len(t['accounting'])==1 and t['history'][-1]['kind']==m['branch']
                for field in ['band','category'] if m['branch']=='BOTH' else [m['branch'].lower()]:
                    assert row[field]==t['history'][-1][field]==t['accounting'][0][field]
        else:
            assert phase=='BOOKED' and m['arm']=='SEQ'
    return len(rows),done,held,min(map(len,groups.values()))
for suite in ['core','pilot','choice','heldout','generated']:
    root=Path('evidence/mosaic')/suite
    runs=load(root/'suite_summary.json')['runs']
    assert len(runs)==len(list(root.glob('*/manifest.json')))
    total=finished=refused=worlds=0
    for run in runs:
        case_id,arm,branch=[run[i] for i in ('case_id','arm','branch')]
        path=root/f'{case_id}_{arm}_{branch}'
        n,done,held,minimum=check(path)
        assert (n,done,minimum)==(run['scheduled_worlds'],run['completed_worlds'],run['minimum_group_size']),(path,n,done,minimum)
        total+=n
        if arm=='MOSAIC':
            assert n==done+held and (case_id=='S8' or minimum>=load(path/'manifest.json')['contract']['k'])
            finished+=done
            refused+=held
            worlds+=n
    print(suite,len(runs),total,'Mosaic',worlds,'done',finished,'held',refused)
