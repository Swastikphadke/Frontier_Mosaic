"""Read-only comparison against the previously supplied Mosaic evidence snapshot."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

def sha(content):
    return hashlib.sha256(content).hexdigest()

def normalized(data):
    return sha(json.dumps(data, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False).encode('ascii'))

def load(raw, name):
    if name.endswith('.jsonl'):
        return [json.loads(line) for line in raw.splitlines() if line.strip()]
    return json.loads(raw)

def fingerprint(path):
    raw=path.read_bytes()
    return [sha(raw),normalized(load(raw,path.name))]

def inventory(root):
    items={}
    for path in root.rglob('*'):
        if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
            raise ValueError('Unexpected link under '+str(root))
        if path.is_file() and path.suffix in {'.json','.jsonl'}:
            items[path.relative_to(root).as_posix()]=fingerprint(path)
    return items

def totals(root):
    report={}
    for suite in ['pilot','core','choice','heldout','generated']:
        folder=root/suite
        def read(path):
            return json.loads(path.read_bytes())
        paths=list(folder.glob('*/worlds/*/truth.json'))
        entry={'disk':[len(list(folder.glob('*/manifest.json'))),len(paths),sum(read(p)['ticket']['phase']=='DONE' for p in paths)]}
        for key,file,rows,n,done in [('summary','suite_summary.json','runs','scheduled_worlds','completed_worlds'),('comparison','comparison.json','reports','expected_worlds','completed_work')]:
            try:
                records=read(folder/file)[rows]
                entry[key]=[len(records),sum(r[n] for r in records),sum(r[done] for r in records)]
            except (FileNotFoundError,KeyError,TypeError) as exc:
                entry[key]='Missing or different schema: '+str(exc)
        report[suite]=entry
    return report

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root', type=Path, help='Original evidence/mosaic root, not mosaic_v2')
    root=ap.parse_args().root.resolve()
    if not root.is_dir():
        ap.error('Missing evidence directory')
    ref=json.loads(Path(__file__).with_name('baseline.json').read_bytes())
    old=ref['files']
    now=inventory(root)
    missing=sorted(old.keys()-now.keys())
    extra=sorted(now.keys()-old.keys())
    changed=sorted(p for p in old.keys()&now.keys() if old[p][1]!=now[p][1])
    byteonly=sorted(p for p in old.keys()&now.keys() if old[p][0]!=now[p][0] and old[p][1]==now[p][1])
    print('Counts are runs / worlds / completed operations across all arms, including unsafe controls.')
    print('Suite        Archive       Local disk    Local summary    Local comparison')
    local=totals(root)
    def fmt(v):
        return '/'.join(map(str,v)) if isinstance(v,list) else v
    for suite,row in local.items():
        print(f"{suite:<12} {fmt(ref['totals'][suite]['disk']):<13} {fmt(row['disk']):<13} {fmt(row['summary']):<16} {fmt(row['comparison'])}")
    print('Original JSON and JSONL files:',len(old),'Local:',len(now))
    for label,paths in [('Missing',missing),('Added',extra),('Changed parsed content',changed),('Byte changes only',byteonly)]:
        print(label,len(paths))
        for p in paths[:12]: print(' ',p)
    if missing or extra or changed or local!=ref['totals']:
        print('DIFFERENCE: inspect provenance. Different content does not establish a product failure.')
        return 1
    print('Parsed contents match the archive.' if byteonly else 'Exact byte match across inventoried files.')
    return 0

if __name__=='__main__':
    sys.exit(main())
