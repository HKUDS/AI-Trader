"""Compile report-specific mechanisms, policy tests and constructive witnesses."""
from fractions import Fraction as F
from .generate_company_revisions import rat

def vector(vs):
    return '⟨'+', '.join(rat(F(v)) for v in vs)+'⟩'

def model(slug):
    # Source constants are imported from the original audited modules.
    if slug=='dbs-nov':
        return """def make (p : Point) : Case :=
  let cap := src_revenue28 - src_revenue27
  let inc := src_revenue27 * src_managementGrowth / 100
  let cost := 1 - (src_profit28 - src_profit27) / cap
  let shares := src_marketCap * 1000 / src_price * p.x6
  let ops : Ops := ⟨src_revenue27, src_profit27, inc, cap, p.x1, p.x2, p.x3,
    cost, p.x4, 0, 0, 0⟩
  ⟨ops, src_profit28-src_fcf28-src_capex28, src_capex28,
   .earnings src_profit27 (1/12) shares p.x5, src_price*(1+src_largeThreshold/100)⟩"""
    if slug=='dbs-may':
        return """def make (p : Point) : Case :=
  let inc := src_salesBase * src_growth / 100
  let rate := src_margin / 100
  let shares := src_marketCap * 1000 / src_quote
  let ops : Ops := ⟨src_salesBase, src_salesBase*rate, inc, inc*p.x2, p.x1, 1,
    p.x3, 1-rate, p.x4, 0, 0, 0⟩
  ⟨ops, 0, 0, .book (src_quote/src_openingPB) src_dps p.x5 shares p.x6,
   src_quote*(1+src_large/100)-src_dps⟩"""
    old,new,ops,wc,capex,roll,normal,tail,move={
      'ai-guidance':('src_wacc','src_wacc','100, 30, inc, inc, p.x1, 1, p.x2, 45/100, 0, p.x3, 0, 1/5','p.x4','10','1','0','p.x6','p.x5'),
      'blackwell':('src_oldWacc','src_wacc','100, 40, inc, inc, 1, p.x1, p.x2, 1/2, p.x3, 0, 0, 1/5','p.x4','10','1','0','p.x6','1'),
      'inventory':('src_oldWacc','src_wacc','200, 100, inc, inc, 1, 1, 1, 1/2, p.x6, 0, src_charge, p.x1','p.x2','p.x3','1','src_charge*p.x1','p.x5','1'),
      'roll-forward':('src_wacc','src_wacc','100, 40, inc, inc, p.x1, 1, p.x2, 1/2, p.x3, 0, 0, 1/5','p.x4','10','p.x5','0','p.x6','1')
    }[slug]
    g={'ai-guidance':'(src_growth/100)','roll-forward':'(src_growth/100)','blackwell':'p.x5','inventory':'p.x4'}[slug]
    oldg='(src_oldGrowth/100)' if slug=='roll-forward' else g
    return f"""def make (p : Point) : Case :=
  let inc := {200 if slug=='inventory' else 100} * src_salesDelta / 100
  let ops : Ops := ⟨{ops}⟩
  let prior := discountedValue (ops.net0-10) ({old}/100) {oldg} 1 1 0 0 1
  ⟨ops, {wc}, {capex}, .discounted ({new}/100) {g} {roll} {tail} ({normal}) 0 1,
   prior * {move}⟩"""

def compile_case(slug,spec,record,stats):
    ns='ReportModels.Thesis.'+spec['name']
    def bind(idx):
        vs=[levels[j] for (_,_,levels),j in zip(spec['axes'],idx,strict=True)]
        if slug=='dbs-may' and not idx[5]:vs[5]='src_peg'
        if slug=='dbs-nov' and not idx[4]:vs[4]='src_multiple'
        return '⟨'+', '.join(v if v.startswith('src_') else rat(F(v)) for v in vs)+'⟩'
    down='true' if slug in ('blackwell','inventory') else 'false'
    flat='true' if slug=='inventory' else 'false'
    grid=' '.join('['+', '.join(rat(F(v)) for v in vs)+']' for _,_,vs in spec['axes'])
    lines=['module','public import ResearchCore.Thesis','public import '+record['module'],
           '@[expose] public section','set_option autoImplicit false','set_option maxHeartbeats 1200000',
           'namespace '+ns,'open ResearchCore.Thesis '+record['module'],
           '-- Parent reading '+spec['parent'],
           '-- '+', '.join(f'x{j+1} = {x[0]}' for j,x in enumerate(spec['axes'])),
           model(slug),'def refPoint : Point := '+bind([0]*6),
           'def baseline := make refPoint','def scenarios : List Point := grid '+grid,
           f'def preserves (p : Point) := premise {down} {flat} (make p)',
           f'def reversals := constrained make refPoint {down} {flat} scenarios',
           'theorem searchSpecification (p : Point) :',
           '    p ∈ reversals ↔ p ∈ scenarios ∧ valid baseline = true ∧ valid (make p) = true ∧',
           '    ¬ (boundary baseline ↔ boundary (make p)) ∧ preserves p = true :=',
           f'  constrained_exact make refPoint p {down} {flat} scenarios',
           'theorem conditions (p : Point) : checked (make p) = some true ↔',
           '    valid (make p) = true ∧ boundary (make p) := guarded_iff _',
           'theorem profitTest (p : Point) (h : (make p).ops.tax < 1) :',
           '    let o := (make p).ops',
           '    o.net0 < net o ↔ o.ramp+o.charge < delivered o*(o.price-o.unitCost)+o.saving :=',
           '  earnings_gain_iff _ h',
           'theorem deliveryTest (p : Point) (hs : 0 < slope (make p))',
           '    (hq : 0 ≤ (make p).ops.funding * (make p).ops.deployment) :',
           '    let a := make p',
           '    a.hurdle < target a ↔',
           '    required a < a.ops.demand * (a.ops.funding*a.ops.deployment) ∧',
           '    required a < a.ops.capacity * (a.ops.funding*a.ops.deployment) :=',
           '  bottlenecks_iff _ hs hq']
    if slug.startswith('dbs'):
        price,div,h=('src_price','0','src_largeThreshold') if slug=='dbs-nov' else ('src_quote','src_dps','src_large')
        lines+=['theorem sourceBuyIff (p : Point) (hv : valid (make p) = true) :',
                f'    assess (make p) (some {price}) (some {div}) (some ⟨{h},none⟩) = some true ↔ boundary (make p) := by',
                f'  rw [buy_rating_iff _ _ _ _ hv (by norm_num [{price}]), ← decision_iff]',
                '  change _ ↔ src_quote*(1+src_large/100)-src_dps < target (make p)' if slug=='dbs-may' else '  simp [make]',
                '  rw [sub_lt_iff_lt_add]' if slug=='dbs-may' else '']
    else:
        lines+=['theorem noPublishedPolicy (p : Point) (spot div : Option ℚ) :',
                '    assess (make p) spot div none = none := no_policy _ _ _']
        if slug=='roll-forward':
            lines+=['theorem conditionalBuyIff (p : Point) (spot div lower : ℚ)',
                    '    (hv : valid (make p) = true) (hp : 0 < spot) :',
                    '    assess (make p) (some spot) (some div) (some ⟨lower,none⟩) = some true ↔',
                    '    spot*(1+lower/100) < target (make p)+div := buy_rating_iff _ _ _ _ hv hp']
        else:
            lines+=['theorem conditionalBandIff (p : Point) (spot div lower upper : ℚ)',
                    '    (hv : valid (make p) = true) (hp : 0 < spot) :',
                    '    assess (make p) (some spot) (some div) (some ⟨lower,some upper⟩) = some true ↔',
                    '    spot*(1+lower/100) < target (make p)+div ∧ target (make p)+div ≤ spot*(1+upper/100) :=',
                    '  interval_rating_iff _ _ _ _ _ hv hp']
    if slug=='inventory':
        lines+=['theorem noncashBridge (p : Point) (z : ℚ) :',
                '    let a := make p',
                '    let o := {a.ops with charge := a.ops.charge+z}',
                '    fcf (cashFor o a.working a.capex) (net o) = fcf (cash a) (net a.ops)+z*a.ops.tax :=',
                '  noncash_effect _ _ _ _',
                'theorem chargeNotTwice :',
                '    fcf (cash baseline) (net baseline.ops) -',
                '    fcf ⟨0,baseline.working,baseline.capex⟩ (net baseline.ops) = src_charge :=',
                '  no_cash_double_count baseline.ops _ _']
    lines+=['theorem baseValid : valid baseline = true ∧ preserves refPoint = true := by decide +kernel']
    crit=stats['cutoff'];axis=1+crit['axis']
    import re
    source_names=set(re.findall(r'\bsrc_\w+',model(slug)+' '+lines[11]+' '+bind([0]*6)))
    names=','.join(sorted(source_names))
    lines += [f'def sliceCase (z : ℚ) := make {{refPoint with x{axis} := z}}',
              'def critical : ℚ := '+rat(F(crit['root'])),
              'theorem sliceEquation (z : ℚ) :',
              '    target (sliceCase z) - (sliceCase z).hurdle = '+rat(F(crit['slope']))+' * (z - critical) := by',
              '  norm_num [sliceCase,make,refPoint,target,value,net,cash,cashFor,fcf,cfo,discountedValue,',
              '    taxChange,pretaxChange,grossChange,costChange,sales,delivered,critical,'+names+']; ring',
              'theorem thresholdIff (z : ℚ) : (sliceCase z).hurdle < target (sliceCase z) ↔ z '+crit['operator']+' critical := by',
              '  rw [← sub_pos, sliceEquation]',
              '  constructor <;> intro h <;> linarith',
              'theorem exactBoundary : beats (sliceCase critical) = false := by',
              '  simp [beats, thresholdIff]',
              'theorem guardedThreshold (z : ℚ) : checked (sliceCase z) = some true ↔',
              '    valid (sliceCase z) = true ∧ z '+crit['operator']+' critical := by',
              '  rw [guarded_iff, ← decision_iff, thresholdIff]']
    benchmark={'dbs-nov':'src_reportedTarget','dbs-may':'src_target'}.get(slug)
    if not benchmark:
        oldW='src_oldWacc' if slug in ('inventory','blackwell') else 'src_wacc'
        oldG={'inventory':'p.x4','blackwell':'p.x5','roll-forward':'(src_oldGrowth/100)','ai-guidance':'(src_growth/100)'}[slug]
        benchmark=f'discountedValue ((make p).ops.net0-10) ({oldW}/100) {oldG} 1 1 0 0 1 * src_target / src_oldTarget'
    param='_p' if slug.startswith('dbs') else 'p'
    lines+=[f'def reportBarrier ({param} : Point) : ℚ := '+benchmark,
            'def meetsReport (p : Point) := decide (reportBarrier p ≤ target (make p))',
            'theorem reportIff (p : Point) (hs : 0 < slope (make p)) :',
            '    meetsReport p = true ↔',
            '    (reportBarrier p - base (make p))/slope (make p) ≤ delivered (make p).ops := by',
            '  simp only [meetsReport,decide_eq_true_eq]',
            '  rw [target_affine,div_le_iff₀ hs,mul_comm (slope (make p))]',
            '  constructor <;> intro h <;> linarith',
            'def reportWitness : Point := '+bind(stats['reportWitness']['index']),
            'theorem reportComparisonReverses : valid (make reportWitness) = true ∧',
            '    preserves reportWitness = true ∧ meetsReport reportWitness ≠ meetsReport refPoint := by decide +kernel']
    for key in ['nearest','joint','matched']:
        w=stats[key]
        if not w:continue
        lines+=[f'def {key}Point : Point := '+bind(w['index']),
                f'theorem {key}Reverses : flip baseline (make {key}Point) = true ∧',
                f'    preserves {key}Point = true ∧ changed refPoint {key}Point = {w["changed"]} := by decide +kernel']
    lines += ['theorem sameSalesAndProfit : sales (make matchedPoint).ops = sales baseline.ops ∧',
              '    net (make matchedPoint).ops = net baseline.ops := by decide +kernel']
    if slug in ['ai-guidance','blackwell','inventory']:
        lines+=['theorem ratingFlipIff (spot div l u : ℚ) (hp : 0 < spot) :',
          '    changesBand baseline (make matchedPoint) spot div l u ↔',
          '    (priceIn (target baseline) spot div l u ∧ ¬priceIn (target (make matchedPoint)) spot div l u) ∨',
          '    (priceIn (target (make matchedPoint)) spot div l u ∧ ¬priceIn (target baseline) spot div l u) :=',
          '  changes_band_iff _ _ _ _ _ _ baseValid.1 (by decide +kernel) hp']
    else:
        lines+=['theorem ratingFlipIff (spot div l : ℚ) (hp : 0 < spot) :',
          '    changesFloor baseline (make matchedPoint) spot div l ↔',
          '    min (target baseline) (target (make matchedPoint)) ≤ spot*(1+l/100)-div ∧',
          '    spot*(1+l/100)-div < max (target baseline) (target (make matchedPoint)) :=',
          '  changes_floor_iff _ _ _ _ _ baseValid.1 (by decide +kernel) hp']
    if stats['joint_controls']:
        points=', '.join(bind(z['index']) for z in stats['joint_controls'])
        lines+=['def separateShocks : List Point := ['+points+']',
                'theorem properSubsetsDoNotReverse : separateShocks.all (fun p =>',
                '    valid (make p) && preserves p && (beats (make p) == beats baseline)) = true := by decide +kernel']
    lines.append('end '+ns)
    return '\n'.join(lines)+'\n'

def evaluation(docs):
    lines=['module','import ReportModels.ThesisBatch','public meta import ResearchCore.Thesis',
           'public meta import ResearchCore.InvestmentChain','public meta import ResearchCore.Finance',
           'public meta import ResearchCore.CompanyRevisions']
    for d in docs:
        lines+=['public meta import '+d['parent_module'],'public meta import '+d['module']]
    lines+=['open ResearchCore.Thesis',
       'def showQ (x : ℚ) : String := s!"{x.num}/{x.den}"',
       'def runCase (slug : String) (make : Point → Case) (refPoint : Point) (preserves : Point → Bool)',
       '    (scenarios reversals : List Point) (barrier : Point → ℚ) (meets : Point → Bool) : IO Unit := do',
       '  for p in scenarios do',
       '    let a := make p',
       '    let o := a.ops',
       '    let vals := [delivered o,sales o,costChange o,grossChange o,pretaxChange o,taxChange o,',
       '      net o,cfo (cash a) (net o),fcf (cash a) (net o),target a,a.hurdle,target a-a.hurdle]',
       '    let coords := [p.x1,p.x2,p.x3,p.x4,p.x5,p.x6]',
       '    let point := String.intercalate "," (coords.map showQ)',
       '    let out := String.intercalate "," (vals.map showQ)',
       '    IO.println s!"CASE|{slug}|{point}|{out}|{valid a}|{beats a}|{preserves p}|{changed refPoint p}|{showQ (barrier p)}|{meets p}"',
       '  for p in reversals do',
       '    let coord := String.intercalate "," ([p.x1,p.x2,p.x3,p.x4,p.x5,p.x6].map showQ)',
       '    IO.println s!"FLIP|{slug}|{coord}"']
    for d in docs:
        prefix=d['module']+'.'
        lines+=['#eval runCase "'+d['slug']+'" '+' '.join(prefix+k for k in ['make','refPoint','preserves','scenarios','reversals','reportBarrier','meetsReport'])]
    return '\n'.join(lines)+'\n'
