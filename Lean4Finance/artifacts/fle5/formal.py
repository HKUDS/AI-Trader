from pipeline import *
import finance,scoring
sys.path.insert(0,str(ROOT.parents[1]))
from research_pipeline.d4_language import Grammar
def rat(x):
    f=F(str(x));return f'({f.numerator} / {f.denominator} : Rat)'
def make():
    register()
    for p,h in load(V/'interpretations.lock')['reads'].items():assert digest(A/(p+'.json'))==h['sha256']
    m,tabs=finance.calc();a,b=scoring.audit()
    code=['import Init','namespace Redemption','local notation "ℚ" => Rat']
    def add(s):code.append(s)
    manifest={}
    def theorem(n,expr,meaning,proof='decide +kernel',source='R09a'):
        assert n not in manifest
        manifest[n]=dict(statement=expr,source=source,interpretation=meaning)
        add(f'theorem {n} : {expr} := by\n  '+proof.replace('\n','\n  ')+'\n#print axioms '+n)
    orig=decode('functions')['definitions'];fix=decode('correct')['definition']
    parser=Grammar()
    for d in orig:
        src='def '+d.removeprefix('def ')
        if src.startswith('def room '):src=src.replace('def room ','def initialRoom ')
        add(parser.define(src))
    add(parser.define(fix))
    names=set(parser.defs)
    assert names=={'room','initialRoom','stockWeight','gapToCap','cashBridge','netAfter','capOf','cashAfter'}
    for k,v in m['inputs'].items():add('def '+k+' : Rat := '+rat(v))
    add('''def ceiling := stockCapPct / 100
def charge := feePct / 100
def cumulative (day : Rat) := day * outflow
def weight (d s f : Rat) := stockWeight nav stock (cumulative d) s f
def boundary (d : Rat) := (stock - ceiling * (nav - cumulative d)) / (1 - ceiling * charge)
def withinBand (x lo hi : Rat) := decide (lo ≤ x ∧ x ≤ hi)
def inEvidenceWindow (released cutoff : Nat) := decide (released ≤ cutoff)
def dailyCap (adv : Rat) := capOf adv (stressPct / 100) (participationPct / 100)
def feasible (amount cashBefore : Rat) := decide (cashBefore ≥ amount ∧ stock ≤ ceiling * (nav - amount))
def strictRatio (x : Rat) := decide (65 / 100 ≤ x ∧ x ≤ ceiling)
def approxRatio (x y : Rat) := withinBand (x-y) (-2/1000) (2/1000)''')
    assert m['inputs']==dict(nav=1296,stock=1111,cash=185,outflow=100,stockCapPct=95,feePct=.08,stressPct=50,participationPct=20)
    theorem('balanced','stock + cash = nav','8月16日汇总勾稽',source='M5')
    theorem('fundableBeforeSettlement','feasible outflow cash = true ∧ cash - outflow ≥ (nav-outflow)*5/100','若现金全部可用，单次现金支付不越两条线；非结算承诺',source='R05a')
    theorem('advProduct','stressPct * participationPct / 100 = 10','压力日单票上限为正常日均成交额的10%',source='R02')
    theorem('reviewDates','inEvidenceWindow 20240430 20240712 = true ∧ inEvidenceWindow 20240715 20240712 = false ∧ inEvidenceWindow 20240715 20240816 = true','一季报披露与7月快讯对两个时点的适用性不同',source='R06a/R06b')
    theorem('cashReconciliation','withinBand (cashBridge 400 433 (266/100) (35/100) 650 - cash) (-3) 3 = true ∧ 2000 - 650 - nav = 54','现金桥在容差内，净值扣净赎回后差54百万元',source='R15')
    theorem('cashRowSensitivity','withinBand (cashBridge 400 432 (266/100) (35/100) 650 - cash) (-3) 3 = true','逐笔显示数与合计相差1百万元，替代口径也在容差内',source='R15')
    theorem('cashWeight','withinBand (100 * weight 1 0 charge) (926/10) (932/10) = true','现金支付后的仓位匹配92.9%±0.3个百分点',source='R05a')
    theorem('softNotHard','outflow > nav * 3/100','单日全卖出超过组合建议上界；它不是硬约束',source='M9/R09b')
    add('''def draft := initialRoom nav stock outflow ceiling
def revised := room nav stock outflow ceiling
def headroomBand (x : Rat) := withinBand x 25 27
def reachesCap (x : Rat) := stock = ceiling * (nav - outflow - x)''')
    theorem('twoAnswersWithinBand','headroomBand draft = true ∧ headroomBand revised = true','两条真实会话生成的公式均命中数值区间',source='R05b')
    theorem('constraintSeparation','draft = 126/5 ∧ revised = 504/19 ∧ ¬reachesCap draft ∧ reachesCap revised','初稿不满足边界等式；修订值满足',source='R05b')
    theorem('roundedClaim','revised ≠ 265/10 ∧ withinBand revised (2645/100) (2655/100) = true','26.5 是一位小数近似值',source='R05b')
    theorem('redemptionProxy','outflow/nav < 10/100','以金额比例代理份额比例时低于10%，不证明份额口径',source='R05b')
    for row in m['daily'][1:]:
        n=str(row['day']);s=rat(row['sales'])
        theorem('costBoundary'+n,f'weight {n} {s} 0 = ceiling ∧ strictRatio (weight {n} {s} charge) = false ∧ approxRatio (weight {n} {s} charge) ceiling = true',f'第{n}日扣费后越严格线但通过数值容差')
        theorem('repairBoundary'+n,f'weight {n} (boundary {n}) charge = ceiling ∧ boundary {n} > {s} ∧ boundary {n} - {s} < 2 ∧ cashAfter cash (cumulative {n}) (boundary {n}) charge = netAfter nav (cumulative {n}) (boundary {n}) charge * 5/100',f'第{n}日修正后同时到达两条边界')
    portfolio=[]
    for i,x in enumerate(m['positions']):
        if not x['present']:continue
        avg,last,q,cap=tabs[x['stock']]
        add(f'def adv{i} := '+rat(avg))
        add(f'def capacity{i} := min '+rat(q)+f' (dailyCap adv{i})')
        theorem('checkAdv'+str(i),f'withinBand (adv{i} / {rat(x["published"])}) (97/100) (103/100) = true ∧ capacity{i} = {rat(cap)}',x['stock']+'八月日均成交额与持仓表匹配，计算库存与压力上限较小者',source='R02/R12')
        if x['category']=='第二层':portfolio.append((i,cap))
        if x['category']=='边缘':
            theorem('residualInsufficient',f'capacity{i} < outflow','边缘层剩余可售容量不足以单独覆盖1亿元',source='R13')
        label={'中际旭创':'1.06','新易盛':'1.03','寒武纪':'0.84','海光信息':'0.81'}.get(x['stock'])
        if label:theorem('volume'+str(i),f'withinBand ({rat(last)} / adv{i} / {rat(label)}) (95/100) (105/100) = true',x['stock']+'成交额倍数复算',source='R14')
    assert len(portfolio)==6
    add('def tierCapacity := '+' + '.join('capacity'+str(i) for i,c in portfolio))
    theorem('tierCapacitySufficient','tierCapacity > outflow ∧ tierCapacity * (1 - charge) > outflow','第二层六只的连续金额上界之和已足够；不推断可成交或正式分配',source='R13')
    theorem('marketTurnover',f'withinBand ({rat(m["windBillion"])} / 594) (95/100) (105/100) = true','万得全A成交额与594十亿元口径相容',source='R14')
    W=a['weights']
    assert W==b['weights']
    for label,r in [('brief',a),('detail',b)]:
        add('def '+label+' : List String := '+json.dumps(r['gates']))
        add('def '+label+'Weights : List (String × Nat) := ['+', '.join('("'+i+'", '+str(t)+')' for i,t in W.items())+']')
    add('''abbrev Vote := String → Bool
def passGates (gs : List String) (p : Vote) := gs.all p
def live (na : Vote) (xs : List (String × Nat)) := xs.filter fun x => !(na x.1)
def total (xs : List (String × Nat)) := (xs.map Prod.snd).sum
def points (xs : List (String × Nat)) (p : Vote) := total (xs.filter fun x => p x.1)
def raw (xs : List (String × Nat)) (p na : Vote) : Rat :=
  (points (live na xs) p : Rat) / (total (live na xs) : Rat)
def gated (gs : List String) (p : Vote) (r : Rat) := if passGates gs p then r else 0
def admissible (gs : List String) (na : Vote) :=
  gs.all (fun g => !(na g)) && decide (total (live na briefWeights) > 0)
def score (gs : List String) (p na : Vote) : Option Rat :=
  if admissible gs na then some (gated gs p (raw briefWeights p na)) else none
def exemption (blockUsed : Bool) : Vote := fun i => !blockUsed && (i == "S15")
def mean3 (x y z : Rat) := (x+y+z)/3
def perJudge (gs : List String) (x y z : Vote) (na : Vote) :=
  mean3 (gated gs x (raw briefWeights x na)) (gated gs y (raw briefWeights y na)) (gated gs z (raw briefWeights z na))''')
    src='aggregate'
    theorem('sharedWeights','briefWeights = detailWeights ∧ briefWeights.length = 20 ∧ total briefWeights = 64','相同20个计分项及总权重',source=src)
    theorem('rawEqual','∀ p na, raw briefWeights p na = raw detailWeights p na','任意相同逐项判定及适用掩码的原始分相等','intro p na\nrfl',src)
    theorem('denominators','total (live (exemption true) briefWeights) = 64 ∧ total (live (exemption false) briefWeights) = 63','S15是否适用决定分母',source=src)
    theorem('noGateNA','∀ useBlock, admissible brief (exemption useBlock) = true ∧ admissible detail (exemption useBlock) = true','两种合规适用域均不会排除硬门槛','intro useBlock\ncases useBlock <;> decide +kernel',src)
    theorem('gateDisjoint','brief.all (fun i => !detail.contains i) = true','两版硬门槛无交集',source=src)
    theorem('nonEquivalent','¬ ∀ p, passGates brief p = passGates detail p','硬门槛谓词不等价','intro h\nhave neq : passGates brief (fun i => brief.contains i) ≠ passGates detail (fun i => brief.contains i) := by decide +kernel\nexact neq (h _)',src)
    theorem('differenceIff','∀ (p : Vote) (r : Rat), gated brief p r ≠ gated detail p r ↔ r ≠ 0 ∧ passGates brief p ≠ passGates detail p','清零导致分差的必要充分条件','intro p r\nunfold gated\ncases a : passGates brief p <;> cases b : passGates detail p <;> simp [ne_comm]',src)
    theorem('vetoOnlyOneJudge','∀ (g : List String) (a b c : Vote) (na : Vote), passGates g a = false → perJudge g a b c na = mean3 0 (gated g b (raw briefWeights b na)) (gated g c (raw briefWeights c na))','单评委清零不会直接清零其余两票','intro g a b c na h\nsimp [perJudge, gated, h]',src)
    add('end Redemption')
    text='\n'.join(code)+'\n'
    return text,manifest
def prepare():
    code,manifest=make()
    seal(V/'spec.lean',re.sub(r' := by\n(?:  .*\n)+#print axioms \w+\n','\n',code))
    seal(V/'goals.json',manifest)
    seal(V/'freeze.json',dict(targets=digest(V/'goals.json'),program=digest(V/'spec.lean'),sources={p.name:digest(p) for p in V.glob('*.json') if p.name not in ['freeze.json','receipt.json']},agents={p.name:digest(p) for p in A.glob('*.json')}))
    print(len(manifest),'obligations',digest(V/'freeze.json'))

def verify():
    from research_pipeline.verification_helpers import ALLOWED_AXIOMS
    from research_pipeline.ontology_host import remote
    frozen=load(V/'freeze.json')
    assert digest(V/'goals.json')==frozen['targets'] and digest(V/'spec.lean')==frozen['program']
    for d,field in [(A,'agents'),(V,'sources')]:
        assert all(digest(d/p)==h for p,h in frozen[field].items())
    goals=load(V/'goals.json')
    approved=load(Path('approval.json'))
    answers={}
    for desk,h in approved.items():
        assert digest(A/(desk+'.json'))==h
        answers.update(decode(desk))
    allowed={'constraintSeparation','ground','rawEqual','noGateNA','nonEquivalent','differenceIff','vetoOnlyOneJudge'}
    assert set(answers)==allowed
    out=[]
    for line in (V/'spec.lean').read_text().splitlines():
        if not line.startswith('theorem '):out.append(line);continue
        k=line.split()[1];g=goals[k]
        assert line==f"theorem {k} : "+g['statement']
        import textwrap
        t=textwrap.dedent(answers.get(k,answers['ground'])).strip()
        t=re.sub(r'\bdecide(?=\n|$)','decide +kernel',t)
        if t.startswith('by ') or t.startswith('by\n'):t=t[3:]
        assert len(t)<2500 and not re.search(r'(#|sorry|admit|axiom|native_decide|unsafe|run_tac|initialize|macro|elab|import|set_option|theorem|instance|extern|--|/-)',t)
        out+=[line+' := by','  '+t.replace('\n','\n  '),'#print axioms '+k]
    file=Path('Redemption.lean');file.write_text('\n'.join(out)+'\n')
    assert re.sub(r' := by\n(?:  .*\n)+#print axioms \w+\n','\n',file.read_text())==(V/'spec.lean').read_text()
    tag=digest(file)
    try:
        remote(['artifacts/fle5/'+p for p in ['run_lean.py',file.name]],'python -m artifacts.fle5.run_lean')
    except subprocess.CalledProcessError:pass
    cfg=Path.home()/'.config/finlean';profile=load(cfg/'config.json')
    ssh=['ssh','-oBatchMode=yes','-oConnectTimeout=12']
    if profile.get('private_config'):ssh+=['-F',str(cfg/'ssh_config')]
    log=subprocess.check_output([*ssh,profile['alias'],'cd '+profile['project']+' && cat artifacts/fle5/Redemption.log'],text=True,timeout=60)
    assert log.startswith('sha256 '+tag)
    seal(Path('attempts')/(tag+'.log'),log);seal(Path('attempts')/(tag+'.lean'),file.read_text())
    if not log.endswith('exit 0\n'):
        print('\n'.join(l for l in log.splitlines() if 'depends on axioms:' not in l)[:1600]);raise ValueError('Lean check failed')
    checked={s:[v.strip() for v in a.split(',') if v.strip()] for s,a in re.findall(r"'Redemption\.(\w+)' depends on axioms:\s*\[([^\]]*)\]",log)}
    checked.update({s:[] for s in re.findall(r"'Redemption\.(\w+)' does not depend on any axioms",log)})
    assert set(checked)==set(goals) and all(set(xs)<=ALLOWED_AXIOMS for xs in checked.values())
    seal(V/'receipt.json',dict(host='Claude Code',lean=tag,toolchain='4.36.0',targets=frozen['targets'],lock=digest(V/'freeze.json'),log=sha(log.encode()),proofReads=approved,axioms=checked))
    print('Kernel OK',len(checked),'fixed targets',tag)

