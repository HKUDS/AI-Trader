"""Install-free diagnostic replay only. Keep the original byte-for-byte models and D4 code/ledger unchanged."""
from pathlib import Path
from .store import PROJECT
from .ontology import ensure

def make_modules(folder):
    folder.mkdir(exist_ok=True,parents=True)
    for mod in ('language','spec','worker'):
        s=(PROJECT/'research_pipeline'/('d4_'+mod+'.py')).read_text()
        if mod=='language':
            s=s.replace('def unit(op,a,b):',"""def unit(op,a,b):
    # This is a separate CONDITIONAL scenario of equal display scales. Not usable for raw share counts.
    if op=='/' and (a,b)==('USDm','shares'):return 'USD/share'""")
        if mod=='spec':
            s=s.replace('from .d4_language','from .e4_shadow_language')
            s=s.replace(r"namespace Frozen\n",r"namespace Frozen\ndef abs (r : ℚ) : ℚ := max r (-r)\n")
            s=s.replace("    pub=dated(d,s['dateBlock'])","""    d=dict(d,blocks=[dict(row) for row in d['blocks']])
    from datetime import datetime
    for b in d['blocks']:
        if b.get('dates'):continue
        for match in re.findall(r'\\b\\d{1,2}-[A-Za-z]{3}-\\d{2}\\b',b['text']):
            try:b['dates']=[datetime.strptime(match,'%d-%b-%y').date().isoformat()]
            except ValueError:continue
    pub=dated(d,s['dateBlock'])""")
            s=s.replace('    d=dict(d,blocks=', '    originalDocument=key(d)\\n    d=dict(d,blocks='.replace('\\n','\n')).replace('document=key(d)','document=originalDocument')
        if mod=='worker':
            s=s.replace('from .d4_language','from .e4_shadow_language').replace('from .d4_spec','from .e4_shadow_spec')
            s=s.replace("BASE,SPEC_UID,PROOF_UID,run,setup","SPEC_UID,PROOF_UID,run,setup")
            s=s.replace("def valid(h):", """BASE=PROJECT/'artifacts'/'e4-shadow-ledger'
def valid(h):""").replace("'d4_language','d4_runtime','d4_spec','d4_worker'","'e4_shadow_language','d4_runtime','e4_shadow_spec','e4_shadow_worker'")
        (folder/('e4_shadow_'+mod+'.py')).write_text(s)
