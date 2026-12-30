from audit import *
def dispatch(step,*args):
 if step=='native':
    import native
    return native.dispatch(*args)
 import prompts
 if step=='audit8':
    import source8
    return source8.dispatch(*args)
 if step in ('parts','join'):
    import longdoc
    (longdoc.makeparts if step=='parts' else longdoc.join)(*args);return
 if step=='book':
    p=D/'excel'/'source.xlsx';p.parent.mkdir(exist_ok=True)
    if not p.exists():shutil.copyfile(BASE.parent/'maotai/public/Nvidia2024.xlsx',p)
    prepare('excel');print(doc('excel')['workbook']['counts']);return
 if step=='develop':
    for k in OLD:prompts.design(k)
 elif step=='register':
    for k in NEW:
        g=result(k,'gold');assert g['eligible'] and len(g['topics'])==12
        print(k,g['identity'],len(g['properties']))
    seal(BASE/'registration.json',{k:[doc(k)['source'],sha(A/(k+'-gold.json')),sha(BASE/'protocol.md'),sha(BASE/'prompts.py')] for k in NEW})
    for k in NEW:prompts.design(k)
 else:
    import pipeline
    pipeline.stage(step,*args)
