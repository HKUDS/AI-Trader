"""Source-bound endpoint check for the independently identified Morningstar CAGR ambiguity."""
from audit import *
from cert import remote
from model import F,rat
from products import pre
def growth():
 k='pairmorning';path=D/k;blocks=doc(k)['blocks'];data={}
 assert sha(file(k))==read(BASE/'registration.json')['morning'][0]
 for yr,i in [(2025,596),(2026,600),(2027,600),(2028,600)]:
    p,box,t=blocks[i]
    hits=re.findall(r'\$(\d+) billion',t)
    token=hits[-1] if yr in [2025,2028] else hits[yr-2026]
    assert p==7 and re.search(r'\$'+token+r' billion',t)
    data[str(yr)]={'block':i,'value':int(token)}
 assert [data[str(y)]['value'] for y in range(2025,2029)]==[115,183,222,249]
 end=blocks[601][2]
 rate,lo,hi=[int(n) for n in re.search(r'(\d+)% CAGR from fiscal (\d+) to fiscal (\d+)',end).groups()]
 assert hi-lo==2 and rate==29
 a=F(data[str(lo)]['value'])-F(1,2);b=F(data[str(hi)]['value'])+F(1,2);p=1+F(rate,100)-F(1,200)
 src=pre+f"""
-- Revenue in USD bn. Factor = 1 + CAGR as a fraction. Inclusive display bands.
theorem twoIntervals (start finish factor : Rat)
    (s : {rat(a)} ≤ start)
    (e : finish ≤ {rat(b)})
    (r : {rat(p)} ≤ factor)
    (growth : finish = start * factor * factor) : False := by
  have hp : (0 : Rat) ≤ {rat(p)} := by decide +kernel
  have ha : (0 : Rat) ≤ {rat(a)} := by decide +kernel
  have first := mulBounds ⟨s, Rat.le_refl⟩ ⟨r, Rat.le_refl⟩ ha hp
  have second := mulBounds first ⟨r, Rat.le_refl⟩ (Rat.mul_nonneg ha hp) hp
  rw [growth] at e
  exact (by decide +kernel : ¬ {rat(a)} * {rat(p)} * {rat(p)} ≤ {rat(b)}) (Rat.le_trans second.1 e)
-- A different start year already printed on p.7 gives a compatible three-interval reading.
theorem threeIntervals :
    (115 : Rat) * {rat(p)} * {rat(p)} * {rat(p)} ≤ 249 ∧
    (249 : Rat) ≤ 115 * {rat(p+F(1,100))} * {rat(p+F(1,100))} * {rat(p+F(1,100))} := by decide +kernel
#print axioms Bounds.twoIntervals
#print axioms Bounds.threeIntervals
end Bounds
"""
 f=path/'Periods.lean';receipt=path/'Periods.log'
 log=receipt.read_text() if receipt.exists() else remote(src)
 assert 'sorry' not in log and 'error:' not in log and hashlib.sha256(src.encode()).hexdigest() in log
 for n in ['twoIntervals','threeIntervals']:assert "'Bounds."+n+"' " in log
 seal(f,src);seal(receipt,log)
 def pct(n,y,j):return round(100*((n/y)**(1/j)-1),3)
 record=dict(page=7,ids=[596,599,600,601],data=data,rate=rate,periods=hi-lo,from26=pct(249,183,2),from25=pct(249,115,3),source=sha(file(k)),proof=sha(f),log=sha(receipt),code=src)
 seal(path/'periods.json',record);print(record['from26'],record['from25'])
