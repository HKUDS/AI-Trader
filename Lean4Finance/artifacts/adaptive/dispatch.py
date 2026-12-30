"""Coordinate existing CLI sessions only. No inference backend, model flag or access to evaluation keys."""
from run_default import *
from sem import call
from concurrent.futures import ThreadPoolExecutor
def run():
 seen=set();active={};failed=set()
 with ThreadPoolExecutor(5) as pool:
    while True:
        for name in list(active):
            if active[name].done():
                try:active[name].result()
                except Exception as ex:
                    print(name,'failed',str(ex)[:180],flush=True);failed.add(name)
                del active[name]
        names={f.stem for f in Path('sessions').glob('*.json')}
        if all(k+'-'+tag in names for k in cases for tag in ('audit','finish')):break
        def rank(tag):
            return any(tag.startswith(s) for s in ('refine','outline','audit','finish'))
        jobs=sorted([p.stem for p in Path('sessions').glob('*.txt') if rank(p.stem.split('-')[1]) and p.stem not in names|set(active)|failed])
        for name in jobs:
            if len(active)<5:active[name]=pool.submit(call,name)
        parts=json.loads(Path('output/segmentation.json').read_text())
        ready=set()
        for k in cases:
            if k+'-math' in names:ready.add(k+'-math')
            if k+'-refine' in names:ready.add(k+'-refine')
            if all(k+'-part'+str(j) in names for j in range(len(parts[k]))):ready.add(k+'-segments')
            path=Path('output/'+k+'-candidates.json')
            if path.exists() and all(k+'-outline'+str(j) in names for j in range(len(json.loads(path.read_text())['batches']))):ready.add(k+'-outline')
        if ready-seen:
            host('prepare');seen|=ready
        if failed and not active:raise RuntimeError(failed)
        time.sleep(4)
 print('all submissions ready',flush=True)
if __name__=='__main__':run()
