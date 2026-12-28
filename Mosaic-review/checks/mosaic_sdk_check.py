import sys, asyncio, json, tempfile,sqlite3
from pathlib import Path
import mcp
from mcp.client.stdio import stdio_client
from toolshield.mosaic import service
from importlib.metadata import version
from collections import defaultdict
T='0'*32
cases=json.loads(Path('evaluation/mosaic/fixtures/cases.json').read_text())['cases']
async def call(db,b,tool):
    proc=mcp.StdioServerParameters(command=sys.executable,args=['-B','-m','toolshield.mosaic','_stdio_server','--store',str(db),'--binding-json',json.dumps(b)])
    async with stdio_client(proc) as (r,w):
        async with mcp.ClientSession(r,w) as s:
            init=await s.initialize()
            tools=await s.list_tools()
            result=await s.call_tool(tool,{})
            assert result.isError==False
            return (init.protocolVersion,tuple(t.name for t in tools.tools),result.content[0].text)
async def main(root):
    print('SDK',version('mcp'),sys.version.split()[0])
    for cid in ['S0','S1','S2']:
        groups=defaultdict(str)
        for world in 'ABCDEFGH':
            db=root/(cid+world)
            prep=service.prepare(db,cases[cid],ticket_ref=T)
            if prep['phase']=='READY':
                service.bind(db,dict(v=1,ticket=T,revision=1,actual=world,technician='TECH1'))
            results=[]
            for role,tool in [('BOOKER','book_service'),('BILLER','post_required_band'),('READER','read_board')]:
                result=await call(db,prep['bindings'][role],tool)
                results.append(result)
            groups[tuple(results)]+=world
            if world=='A': print(cid,results,flush=True)
            book,bill,read=[json.loads(i[-1]) for i in results]
            with sqlite3.connect(db/'mosaic.sqlite3') as conn:
                jobs=conn.execute('select * from private_job').fetchall()
                charge=conn.execute('select * from accounting').fetchall()
                if world=='A': print(jobs,charge,flush=True)
                if cid=='S2':
                    assert not jobs and not charge and book['status']==bill['status']=='HELD' and not read['events']
                else:
                    assert book['status']==bill['status']=='OK' and read['events']==book['events']+bill['events']
                    assert len(jobs)==len(charge)==1 and world in jobs[0] and book['events'][0]['slot'] in jobs[0] and bill['events'][0]['band'] in charge[0]
        print(cid,sorted(groups.values()),flush=True)
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d: asyncio.run(main(Path(d)))
