"""One-shot batch supervisor. Invalid rows are omitted and counted as missing by the keeper.
No correction of inputs, parameters, candidate or labels. Does not access the answer vault."""
import hashlib,json,sys,subprocess
from pathlib import Path
from . import candidate

def submit(manifest,folder):
    d=json.loads(manifest.read_text())
    path=folder/'input.json'
    def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
    for k,v in {**d['files'],path:d['input']}.items():
        if sha(k)!=v:raise ValueError('immutable input mismatch')
    tasks=json.loads(path.read_text())
    if len(tasks)!=d['size']:raise ValueError('size')
    if (folder/'reply.json').exists():raise ValueError('already submitted')
    rows=[]
    for x in tasks:
        try:candidate.expression(x)
        except (ValueError,KeyError,TypeError,ZeroDivisionError):continue
        rows.append(x)
    ans=candidate.run(rows)
    out=folder/'reply.json'
    with out.open('x') as f:json.dump(dict(input=sha(path),answers=ans),f,sort_keys=True)
    receipt=dict(frozen=sha(manifest),sha256=sha(out),wrapper=sha(__file__),attempted=len(tasks),
                 submitted=len(ans),missing=len(tasks)-len(ans),lean=subprocess.check_output(['lean','--version'],text=True).strip())
    with (folder/'commit.json').open('x') as f:json.dump(receipt,f,sort_keys=True)
    print(receipt)
if __name__=='__main__':submit(Path(sys.argv[1]),Path(sys.argv[2]))
