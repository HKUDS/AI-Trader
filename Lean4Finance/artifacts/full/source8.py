"""Originals-only intake. Re-read source bytes; independent of previous models and judgments."""
from audit import *
import longdoc,prompts
V=BASE/'v8'
protocol="""Use compact JSON under about 3500 tokens. Avoid long reasoning and verbose arrays. Focus on decisive dependencies. Separate actual conditions from assumptions and all unsupported equalities. Include proposed financial identities worth checking under declared conditions even if the premises are incomplete. Additional top-level arrays:
"conditions":[[1-based rule number,"explicit" or "definition" or "conditional",brief scope condition,evidence line IDs]],
"observations":[[financial claim to check,ids,source ambiguity or possible defect]], "basis":{"variableName":[asOf,shareCountBasis,precisionMeaning]}.
Include financial summary identities, margins, valuation ratios or actual spreadsheet dependencies where applicable. For a spreadsheet, use values as stored, not cell coordinates or constants in formulas. Raw percentages stored as decimals are ratios. Follow original formula references. For market data distinguish share-based measures from aggregate figures, negotiated or rounded targets from quotes. Keep concise; do not omit a scope condition to make something provable. USDtn for trillions.\n"""
def emitmodel(k):
 emit(k,'design',guide+protocol+prompts.model+longdoc.scope(k))
def intake(k):
 p=file(k);b,m=extract(p)
 if not b or not re.search(r'\b(NVIDIA|NVDA)\b',' '.join(x[2] for x in b),re.I):raise ValueError('需英文 NVIDIA 公司资料')
 seal(D/k/'input.json',dict(name=k,source=sha(p),blocks=b,**m))
 if len(source(k))>205000:
    longdoc.makeparts(k)
 else:emitmodel(k)
 print(k,len(b),m['pages'],len(source(k)))
def register():
 mapping={}
 for old,row in read(BASE/'verified.json')['cases'].items():
    p=file(old);assert sha(p)==row['source']
    k='v8'+sha(p)[:18];mapping[old]=k
    d=D/k;d.mkdir(exist_ok=True);dest=d/p.name
    if not dest.exists():shutil.copyfile(p,dest);dest.chmod(0o400)
    assert sha(dest)==sha(p)
    intake(k)
 assert len(set(mapping.values()))==len(mapping)==10
 seal(V/'map.json',mapping)
def merge(k):
 longdoc.join(k,write_design=False)
 emitmodel(k)
def dispatch(cmd,*args):
 if cmd in ('register','merge','intake'):return globals()[cmd](*args)
 import work8
 return work8.dispatch(cmd,*args)
