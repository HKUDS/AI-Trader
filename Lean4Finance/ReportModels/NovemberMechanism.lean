module
public import ReportModels.NovemberSupport
public import ReportModels.NovemberGlobal

@[expose] public section
set_option autoImplicit false
set_option maxHeartbeats 1600000
namespace ReportModels.NovemberMechanism
open ResearchCore.SourceAudit ResearchCore.MetricPolicy
open ReportModels.NovemberTable
abbrev S := ReportModels.NovemberSupport.Support

/-- All flows in USD million. Volumes are equivalent orders at reference prices,
    not physical GPUs. The five factors refer to successive, conditional subsets. -/
structure Funnel where
  realize : ℚ
  procure : ℚ
  capture : ℚ
  fund : ℚ
  ready : ℚ

def industry : Metric ⟨.cloudIndustry,.forward,.undisclosed "cloud",.historical,20261120⟩
    .backlog .usdBillion := ⟨2500,"p1.industry"⟩

def released (x : Funnel) := (billion industry).value * x.realize
def procurement (x : Funnel) := released x * x.procure
def awards (x : Funnel) := procurement x * x.capture
def funded (x : Funnel) := awards x * x.fund
def eligible (x : Funnel) := funded x * x.ready

def fraction (x : ℚ) := 0 ≤ x ∧ x ≤ 1
def fractions (x : Funnel) := fraction x.realize ∧ fraction x.procure ∧ fraction x.capture ∧
  fraction x.fund ∧ fraction x.ready

structure Inputs where
  funnel : Funnel
  memory : ℚ
  packaging : ℚ
  priceIndex : ℚ
  otherSales : ℚ
  overlap : ℚ
  otherCost : ℚ
  unitCost : ℚ
  launch : ℚ
  tariff : ℚ
  cashOpex : ℚ
  depreciation : ℚ
  taxes : ℚ
  otherNet : ℚ
  noncash : ℚ
  working : ℚ
  capex : ℚ
  principal : ℚ
  jan27 : ℚ
  jan28 : ℚ
  shares : ℚ
  dividend : ℚ

def units (x : Inputs) := min (eligible x.funnel) (min x.memory x.packaging)
def channelSales (x : Inputs) := units x * x.priceIndex
def sales (x : Inputs) := x.otherSales - x.overlap + channelSales x
def cost (x : Inputs) := x.otherCost + units x * x.unitCost + x.launch + x.tariff
def gross (x : Inputs) := sales x - cost x
def ebitda (x : Inputs) := gross x - x.cashOpex
def operating (x : Inputs) := ebitda x - x.depreciation
def deduction (x : Inputs) := x.cashOpex + x.depreciation + x.taxes - x.otherNet
def net (x : Inputs) := operating x - x.taxes + x.otherNet
def cfo (x : Inputs) := net x + x.depreciation + x.noncash - x.working
def freeCash (x : Inputs) (principalIncluded : Bool) :=
  cfo x - x.capex - (if principalIncluded then x.principal else 0)
def cyProfit (x : Inputs) := net x - x.jan28 + x.jan27
def eps (x : Inputs) := cyProfit x / x.shares
def target (x : Inputs) := market.targetPE * eps x
def returnPct (x : Inputs) := ((target x + x.dividend) / market.quote - 1)*100
def clears (x : Inputs) (small : Bool) :=
  Clears market.quote (target x) (ResearchCore.GlobalThesis.threshold market small) x.dividend

def valid (x : Inputs) : Prop :=
  fractions x.funnel ∧ 0 ≤ x.memory ∧ 0 ≤ x.packaging ∧ 0 < x.priceIndex ∧
  0 ≤ x.overlap ∧ x.overlap ≤ x.otherSales ∧ x.overlap ≤ channelSales x ∧
  0 ≤ x.unitCost ∧ 0 ≤ x.otherCost ∧ 0 ≤ x.launch ∧ 0 ≤ x.tariff ∧ 0 ≤ x.cashOpex ∧
  0 ≤ x.depreciation ∧ 0 ≤ x.capex ∧ 0 ≤ x.principal ∧ 0 < x.shares ∧ 0 ≤ x.dividend

def cyScope : Scope := ⟨.nvda,.cy 2027,.undisclosed "matched",.scenario,20261120⟩
def typedTarget (x : Inputs) :=
  (calendarEPS 20261120 (.undisclosed "matched")
     ⟨cyProfit x,"FY28-Jan28+Jan27"⟩ ⟨x.shares,"CY27 denominator"⟩).map price13

theorem typed_target_agrees (x : Inputs) (hs : 0 < x.shares) :
    (typedTarget x).map (fun y => y.value) = some (target x) := by
  simp [typedTarget,calendarEPS,hs,price13,target,eps,market]

theorem cash_policies (x : Inputs) :
    freeCash x false - freeCash x true = x.principal := by
  simp [freeCash]

theorem accounting (x : Inputs) : net x = gross x - deduction x := by
  unfold net operating ebitda deduction
  ring

def required (x : Inputs) (goal : ℚ) := (goal-x.otherSales+x.overlap)/x.priceIndex

/-- Exact joint threshold, including overlap and an adverse price change. -/
theorem sales_iff (x : Inputs) (goal : ℚ) (hp : 0 < x.priceIndex) :
    goal ≤ sales x ↔ required x goal ≤ eligible x.funnel ∧
      required x goal ≤ x.memory ∧ required x goal ≤ x.packaging := by
  unfold required
  rw [← le_min_iff,← le_min_iff,div_le_iff₀ hp]
  unfold sales channelSales units
  constructor <;> intro h <;> linarith

theorem exact_price_gate (x : Inputs) (hu : 0 < units x) :
    72/100 * sales x ≤ gross x ↔
    (cost x / (28/100) - x.otherSales + x.overlap) / units x ≤ x.priceIndex := by
  rw [div_le_iff₀ hu]
  unfold gross sales channelSales
  constructor <;> intro h <;> linarith

theorem ramp_reversal (x : Inputs) (increment addedCost : ℚ) :
    let y := { x with otherSales := x.otherSales + increment, launch := x.launch + addedCost }
    net y < net x ↔ increment < addedCost := by
  simp only [net,operating,ebitda,gross,sales,channelSales,cost,units]
  constructor <;> intro h <;> linarith

theorem no_delivery_if_unfunded (x : Inputs) (h : x.funnel.fund = 0)
    (m : 0 ≤ x.memory) (p : 0 ≤ x.packaging) : units x = 0 := by
  simp [units,eligible,funded,h,min_eq_left (le_min m p)]

theorem competition_monotone (x : Inputs) (s : ℚ) (hs : s ≤ x.funnel.capture)
    (hp : 0 ≤ procurement x.funnel) (hf : 0 ≤ x.funnel.fund)
    (hr : 0 ≤ x.funnel.ready) (price : 0 ≤ x.priceIndex) :
    sales {x with funnel := {x.funnel with capture := s}} ≤ sales x := by
  apply add_le_add le_rfl
  apply mul_le_mul_of_nonneg_right _ price
  apply min_le_min _ le_rfl
  exact mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_right
    (mul_le_mul_of_nonneg_left hs hp) hf) hr

/-- Bounds are unknowns to be independently substantiated. The required volume
    and price floor must jointly cover the gap. The last two limits are joint. -/
structure Bounds where
  low : Funnel
  volume : ℚ
  price : ℚ
  maxShift : ℚ
  maxShares : ℚ

def hurdle (small : Bool) : ℚ :=
  market.quote * (1 + ResearchCore.GlobalThesis.threshold market small / 100)

def admissible (b : Bounds) (small : Bool) :=
  fractions b.low ∧ 0 ≤ b.volume ∧ 0 < b.price ∧
  b.volume ≤ eligible b.low ∧ 309780 ≤ b.volume * b.price ∧
  0 < b.maxShares ∧ hurdle small * b.maxShares < 13*(397591 - b.maxShift)

/-- Realized lower bounds for an if-then guarantee. Matching these values in a
    constructed world is not evidence that an analyst supplied the certificates. -/
def supports (x : Inputs) (b : Bounds) (small : Bool) : S where
  scope := x.overlap = 0
  other := 424153 ≤ x.otherSales
  realize := b.low.realize ≤ x.funnel.realize
  procure := b.low.procure ≤ x.funnel.procure
  capture := b.low.capture ≤ x.funnel.capture
  fund := b.low.fund ≤ x.funnel.fund
  ready := b.low.ready ≤ x.funnel.ready
  paid := b.volume ≤ eligible x.funnel
  memory := b.volume ≤ x.memory
  pack := b.volume ≤ x.packaging
  price := b.price ≤ x.priceIndex
  deduct := deduction x ≤ 13084076/100
  timing := x.jan28-x.jan27 ≤ b.maxShift
  shares := x.shares ≤ b.maxShares
  ratio := ReportModels.NovemberGlobal.necessaryRatio small * (market.quote / market.forwardPE) < eps x
  cost := cost x ≤ 28/100 * sales x
  cfo := x.working + x.capex + x.principal - x.depreciation - x.noncash ≤ 55246
  pricingRule := False

theorem funnel_monotone (l v : Funnel) (hl : fractions l) (hv : fractions v)
    (r : l.realize ≤ v.realize) (p : l.procure ≤ v.procure)
    (c : l.capture ≤ v.capture) (f : l.fund ≤ v.fund) (e : l.ready ≤ v.ready) :
    eligible l ≤ eligible v := by
  have h0 : 0 ≤ (billion industry).value := by decide +kernel
  have h1 := mul_le_mul_of_nonneg_left r h0
  have h2 := mul_le_mul h1 p hl.2.1.1 (mul_nonneg h0 hv.1.1)
  have h3 := mul_le_mul h2 c hl.2.2.1.1 (mul_nonneg (mul_nonneg h0 hv.1.1) hv.2.1.1)
  have h4 := mul_le_mul h3 f hl.2.2.2.1.1
    (mul_nonneg (mul_nonneg (mul_nonneg h0 hv.1.1) hv.2.1.1) hv.2.2.1.1)
  exact mul_le_mul h4 e hl.2.2.2.2.1
    (mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg h0 hv.1.1) hv.2.1.1) hv.2.2.1.1) hv.2.2.2.1.1)

theorem sufficient_sales (x : Inputs) (b : Bounds) (small : Bool)
    (ha : admissible b small) (hv : fractions x.funnel)
    (h : ReportModels.NovemberSupport.sales (supports x b small)) :
    733933 ≤ sales x := by
  obtain ⟨low,v,p,k,d,_⟩ := ha
  obtain ⟨s,o,⟨orders,m,pk⟩,price⟩ := h
  have order : b.volume ≤ eligible x.funnel := by
    rcases orders with ⟨r,pr,c,f,e⟩ | paid
    · exact k.trans (funnel_monotone _ _ low hv r pr c f e)
    · exact paid
  have vol : b.volume ≤ units x := le_min order (le_min m pk)
  have prod : b.volume*b.price ≤ channelSales x :=
    mul_le_mul vol price p.le (v.trans vol)
  change x.overlap = 0 at s
  change 424153 ≤ x.otherSales at o
  unfold sales
  linarith

theorem sufficient_profit (x : Inputs) (b : Bounds) (small : Bool)
    (ha : admissible b small) (hv : fractions x.funnel)
    (hm : 72/100 * sales x ≤ gross x)
    (h : ReportModels.NovemberSupport.profit (supports x b small)) : 397591 ≤ net x := by
  have hs := sufficient_sales x b small ha hv h.1
  have hd : deduction x ≤ 13084076/100 := h.2
  rw [accounting]
  linarith

theorem business_to_buy (x : Inputs) (b : Bounds) (small : Bool)
    (ha : admissible b small) (hv : fractions x.funnel)
    (hm : 72/100 * sales x ≤ gross x)
    (hs : 0 < x.shares) (hd : 0 ≤ x.dividend)
    (h : ReportModels.NovemberSupport.buy (supports x b small)) : clears x small := by
  change hurdle small < target x + x.dividend
  apply lt_of_lt_of_le _ (le_add_of_nonneg_right hd)
  rcases h with ⟨hp,timing,shares⟩ | ratio
  · have n := sufficient_profit x b small ha hv hm hp
    have hj : x.jan28-x.jan27 ≤ b.maxShift := timing
    have pos : 0 ≤ hurdle small := by cases small <;> decide +kernel
    have h1 := (mul_le_mul_of_nonneg_left (show x.shares ≤ b.maxShares from shares) pos).trans_lt ha.2.2.2.2.2.2
    change hurdle small < 13 * (cyProfit x / x.shares)
    rw [← mul_div_assoc,lt_div_iff₀ hs]
    unfold cyProfit
    linarith
  · have eq : hurdle small = 13 * (ReportModels.NovemberGlobal.necessaryRatio small * (market.quote/market.forwardPE)) := by
      cases small <;> decide +kernel
    rw [eq]
    exact mul_lt_mul_of_pos_left ratio (by decide +kernel : (0 : ℚ) < 13)

theorem margin_by_cost (x : Inputs) (b : Bounds) (small : Bool)
    (h : ReportModels.NovemberSupport.marginFromCosts (supports x b small)) :
    72/100 * sales x ≤ gross x := by
  have hc : cost x ≤ 28/100 * sales x := h.2
  unfold gross
  linarith

theorem sufficient_cash (x : Inputs) (b : Bounds) (small : Bool)
    (ha : admissible b small) (hv : fractions x.funnel) (hm : 72/100 * sales x ≤ gross x)
    (h : ReportModels.NovemberSupport.freeCash (supports x b small)) :
    342345 ≤ freeCash x true := by
  have n := sufficient_profit x b small ha hv hm h.1
  have c : x.working + x.capex + x.principal - x.depreciation - x.noncash ≤ 55246 := h.2
  simp only [freeCash,cfo,ite_true]
  linarith

theorem price_for_profit (x : Inputs) (u : 0 < units x) (p : ℚ) :
    p ≤ net x ↔
      (p + cost x + deduction x - x.otherSales + x.overlap) / units x ≤ x.priceIndex := by
  rw [accounting,div_le_iff₀ u]
  unfold gross sales channelSales
  constructor <;> intro h <;> linarith

theorem no_demand_growth_guarantee (x : Inputs)
    (h : x.memory ≤ eligible x.funnel) (k : x.memory ≤ x.packaging)
    (y : Funnel) (more : eligible x.funnel < eligible y) :
    sales {x with funnel := y} = sales x := by
  simp [sales,channelSales,units,min_eq_left k,min_eq_right h,min_eq_right (h.trans more.le)]

/-- Turn the demand narrative into independently testable requests for bounds.
    No reference calibration of the five unknown factors is used in these results. -/
def realizedFraction (x : Funnel) := x.realize * x.procure * x.capture * x.fund * x.ready

theorem industry_amount (x : Funnel) : eligible x = 2500000 * realizedFraction x := by
  unfold eligible funded awards procurement released realizedFraction
  rw [show (billion industry).value = 2500000 by decide +kernel]
  ring

theorem implied_conditions (x : Inputs) (base : x.otherSales = 424153)
    (distinct : x.overlap = 0) (price : x.priceIndex = 1) :
    733933 ≤ sales x ↔ 123912/1000000 ≤ realizedFraction x.funnel ∧
      309780 ≤ x.memory ∧ 309780 ≤ x.packaging := by
  have p : 0 < x.priceIndex := by linarith
  have r : required x 733933 = 309780 := by
    unfold required
    rw [price,base,distinct]
    norm_num
  rw [sales_iff x _ p,r,industry_amount]
  have eq : (309780 ≤ 2500000 * realizedFraction x.funnel) ↔
      (123912/1000000 ≤ realizedFraction x.funnel) := by
    constructor <;> intro h <;> linarith
  rw [eq]

theorem product_gate (c t other : ℚ) (pos : 0 < other) :
    t ≤ c * other ↔ t / other ≤ c :=
  (div_le_iff₀ pos).symm

theorem one_stage_ceiling (c t other : ℚ)
    (hc : 0 ≤ c) (h : other ≤ 1) (s : t ≤ c * other) : t ≤ c :=
  s.trans (mul_le_of_le_one_right hc h)

theorem price_capacity_tradeoff (x : Inputs) (p : 0 < x.priceIndex)
    (base : x.otherSales = 424153) (distinct : x.overlap = 0) :
    733933 ≤ sales x ↔ 309780 / x.priceIndex ≤ eligible x.funnel ∧
      309780 / x.priceIndex ≤ x.memory ∧ 309780 / x.priceIndex ≤ x.packaging := by
  have req : required x 733933 = 309780 / x.priceIndex := by
    unfold required
    rw [base,distinct]
    norm_num
  rw [sales_iff x _ p,req]

end ReportModels.NovemberMechanism
