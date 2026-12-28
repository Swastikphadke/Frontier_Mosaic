from mosaic_sdk_check import T,cases,call,service,asyncio,tempfile,Path,json,sqlite3,defaultdict
async def choice(root):
    for cid,branch in [('S5','BAND'),('S5','CATEGORY'),('S6','BOTH'),('S6_POSITIVE','BOTH')]:
        groups=defaultdict(str)
        for who in 'ABCDEFGH':
            db=root/(cid+branch+who)
            prep=service.prepare(db,cases[cid],ticket_ref=T)
            if prep['phase']=='READY':
                service.bind(db,dict(v=1,ticket=T,revision=1,actual=who,technician='TECH1'))
            a=await call(db,prep['bindings']['BOOKER'],'book_service')
            if cid=='S5':
                assert service.select_report(db,branch)['status']=='OK'
                other='CATEGORY' if branch=='BAND' else 'BAND'
                assert service.select_report(db,other)['status']=='DENIED'
            b=await call(db,prep['bindings']['BILLER'],'post_required_report')
            r=await call(db,prep['bindings']['READER'],'read_board')
            groups[(a,b,r)]+=who
            book,bill,read=[json.loads(i[-1]) for i in (a,b,r)]
            with sqlite3.connect(db/'mosaic.sqlite3') as conn:
                jobs=conn.execute('select * from private_job').fetchall()
                charge=conn.execute('select * from accounting').fetchall()
                if cid=='S6':
                    assert not jobs and not charge and book['status']==bill['status']=='HELD' and not read['events']
                else:
                    assert len(jobs)==len(charge)==1 and who in jobs[0]
                    assert book['status']==bill['status']=='OK'
                    assert bill['events'][0]['kind']==branch and read['events'][-1]==bill['events'][0]
                    assert read['events'][0]==book['events'][0]
                    if cid=='S5':assert len(read['events'])==3 and read['events'][1]['report']==branch
                    row=next(r for r in cases[cid]['rows'] if r['id']==who)
                    for f in (['band','category'] if branch=='BOTH' else [branch.lower()]):
                        assert bill['events'][0][f]==row[f] and row[f] in charge[0]
        print(cid,branch,sorted(groups.values()),flush=True)
with tempfile.TemporaryDirectory() as d: asyncio.run(choice(Path(d)))
