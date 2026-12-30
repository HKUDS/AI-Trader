module
public import ResearchCore.CashFlow
public import Mathlib.Tactic.Linarith
public import Mathlib.Tactic.FieldSimp
public import Mathlib.Tactic.Ring

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.InvestmentChain
open ResearchCore.Finance

/-- All financial amounts use one declared currency and million-unit scale.
The model describes a conditional aggregate response, not an empirical law. -/
structure Inputs where
  opportunity : ℚ
  capacity : ℚ
  funding : ℚ
  readiness : ℚ
  pricing : ℚ
  netMargin : ℚ
  cashConversion : ℚ
  capex : ℚ
  priorProfit : ℚ
  priorWeight : ℚ
  dilutedShares : ℚ
  pe : ℚ
  referencePrice : ℚ
  dividend : ℚ
  deriving Repr, DecidableEq

def Valid (m : Inputs) : Prop :=
  0 ≤ m.opportunity ∧ 0 ≤ m.capacity ∧
  0 ≤ m.funding ∧ m.funding ≤ 1 ∧ 0 ≤ m.readiness ∧ m.readiness ≤ 1 ∧
  0 ≤ m.pricing ∧ 0 ≤ m.netMargin ∧ m.netMargin ≤ 1 ∧
  0 ≤ m.cashConversion ∧ 0 ≤ m.capex ∧ 0 ≤ m.priorProfit ∧
  0 ≤ m.priorWeight ∧ m.priorWeight ≤ 1 ∧
  0 < m.dilutedShares ∧ 0 < m.pe ∧ 0 < m.referencePrice ∧ 0 ≤ m.dividend
instance (m : Inputs) : Decidable (Valid m) := by unfold Valid; infer_instance

def revenue (opportunity capacity funding readiness pricing : ℚ) : ℚ :=
  min opportunity capacity * funding * readiness * pricing
def profit (sales margin : ℚ) : ℚ := sales*margin
def operatingCash (earnings conversion : ℚ) : ℚ := earnings*conversion
def freeCash (cfo capex : ℚ) : ℚ := cfo-capex
def periodProfit (earlier later weight : ℚ) : ℚ := weight*earlier+(1-weight)*later
def eps (earnings dilutedShares : ℚ) : ℚ := earnings/dilutedShares
def priceTarget (epsValue multiple : ℚ) : ℚ := epsValue*multiple
def totalReturn (target quote dividend : ℚ) : ℚ := 100*((target+dividend)/quote-1)

inductive CapClass where | large | small deriving DecidableEq, Repr
def buyThreshold : CapClass → ℚ | .large => 10 | .small => 15
def buyCriterion (cap : CapClass) (months : Nat) (expectedReturn : ℚ) : Option Bool :=
  if months=12 then some (decide (buyThreshold cap < expectedReturn)) else none

structure Trace where
  sales : ℚ
  earnings : ℚ
  cfo : ℚ
  fcf : ℚ
  alignedEarnings : ℚ
  earningsPerShare : ℚ
  target : ℚ
  expectedReturn : ℚ
  buy : Option Bool
  deriving Repr, DecidableEq

def compute (m : Inputs) (cap : CapClass) (months : Nat) : Trace :=
  let r := revenue m.opportunity m.capacity m.funding m.readiness m.pricing
  let n := profit r m.netMargin
  let c := operatingCash n m.cashConversion
  let aligned := periodProfit m.priorProfit n m.priorWeight
  let e := eps aligned m.dilutedShares
  let target := priceTarget e m.pe
  ⟨r,n,c,freeCash c m.capex,aligned,e,target,
   totalReturn target m.referencePrice m.dividend,
   buyCriterion cap months (totalReturn target m.referencePrice m.dividend)⟩

def checked (m : Inputs) (cap : CapClass) (months : Nat) : Option Trace :=
  if Valid m then some (compute m cap months) else none

theorem checked_sound (m : Inputs) (cap : CapClass) (months : Nat) (t : Trace)
    (h : checked m cap months = some t) : Valid m ∧ t=compute m cap months := by
  by_cases hv : Valid m
  · simp [checked,hv] at h; exact ⟨hv,h.symm⟩
  · simp [checked,hv] at h

theorem invalid_rejected (m : Inputs) (cap : CapClass) (months : Nat) (h : ¬ Valid m) :
    checked m cap months = none := by simp [checked,h]

/-- A future share count and a period bridge must be supplied explicitly.
Attestation is a declared modelling premise, not independent semantic approval. -/
def resolve (m : Inputs) (shares weight : Option ℚ) (bridgeAttested : Bool)
    (observedAt quoteDate asOf : Nat) (cap : CapClass) (months : Nat) : Option Trace := do
  if !bridgeAttested || asOf < observedAt || asOf < quoteDate then none else do
    let s ← shares
    let w ← weight
    checked {m with dilutedShares:=s,priorWeight:=w} cap months

theorem missing_shares_rejected (m : Inputs) (w : Option ℚ) (ack : Bool)
    (o q d : Nat) (cap : CapClass) (months : Nat) :
    resolve m none w ack o q d cap months = none := by simp [resolve]
theorem missing_bridge_rejected (m : Inputs) (s : Option ℚ) (ack : Bool)
    (o q d : Nat) (cap : CapClass) (months : Nat) :
    resolve m s none ack o q d cap months = none := by simp [resolve]
theorem unacknowledged_bridge_rejected (m : Inputs) (s w : Option ℚ)
    (o q d : Nat) (cap : CapClass) (months : Nat) :
    resolve m s w false o q d cap months = none := by simp [resolve]
theorem future_observation_rejected (m : Inputs) (s w : Option ℚ) (ack : Bool)
    (o q d : Nat) (cap : CapClass) (months : Nat) (h : d<o) :
    resolve m s w ack o q d cap months = none := by simp [resolve,h]

theorem funding_zero (o c r p : ℚ) : revenue o c 0 r p = 0 := by simp [revenue]
theorem readiness_zero (o c f p : ℚ) : revenue o c f 0 p = 0 := by simp [revenue]
theorem capacity_binds (o c f r p : ℚ) (h : c≤o) :
    revenue o c f r p = c*f*r*p := by simp [revenue,min_eq_right h]
theorem revenue_nonnegative (o c f r p : ℚ)
    (ho : 0≤o) (hc : 0≤c) (hf : 0≤f) (hr : 0≤r) (hp : 0≤p) :
    0≤revenue o c f r p :=
  mul_nonneg (mul_nonneg (mul_nonneg (le_min ho hc) hf) hr) hp
theorem opportunity_monotone (o₁ o₂ c f r p : ℚ) (ho : o₁≤o₂)
    (hf : 0≤f) (hr : 0≤r) (hp : 0≤p) :
    revenue o₁ c f r p ≤ revenue o₂ c f r p := by
  exact mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_right
    (mul_le_mul_of_nonneg_right (min_le_min ho le_rfl) hf) hr) hp
theorem funding_monotone (o c f₁ f₂ r p : ℚ) (ho : 0≤o) (hc : 0≤c)
    (hf : f₁≤f₂) (hr : 0≤r) (hp : 0≤p) :
    revenue o c f₁ r p ≤ revenue o c f₂ r p := by
  exact mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_right
    (mul_le_mul_of_nonneg_left hf (le_min ho hc)) hr) hp
theorem profit_monotone_fixed_margin (r₁ r₂ m : ℚ) (hr : r₁≤r₂) (hm : 0≤m) :
    profit r₁ m ≤ profit r₂ m := mul_le_mul_of_nonneg_right hr hm
theorem cash_monotone_fixed_conversion (n₁ n₂ k : ℚ) (hn : n₁≤n₂) (hk : 0≤k) :
    operatingCash n₁ k ≤ operatingCash n₂ k := mul_le_mul_of_nonneg_right hn hk
theorem capex_increase_reduces_fcf (c k₁ k₂ : ℚ) (h : k₁≤k₂) :
    freeCash c k₂ ≤ freeCash c k₁ := by dsimp [freeCash]; linarith
theorem cash_bridge_conserves (c k : ℚ) : freeCash c k+k=c := by dsimp [freeCash]; ring
theorem calendar_bridge_monotone (old new₁ new₂ w : ℚ) (h : new₁≤new₂) (hw : w≤1) :
    periodProfit old new₁ w ≤ periodProfit old new₂ w := by
  dsimp [periodProfit]
  have hw' : 0≤1-w := by linarith
  have hm := mul_le_mul_of_nonneg_left h hw'
  linarith
theorem fiscal_calendar_difference (old next weight : ℚ) :
    next-periodProfit old next weight = weight*(next-old) := by unfold periodProfit; ring
theorem target_monotone_profit (n₁ n₂ s pe : ℚ) (hn : n₁≤n₂) (hs : 0<s) (hp : 0≤pe) :
    priceTarget (eps n₁ s) pe ≤ priceTarget (eps n₂ s) pe :=
  mul_le_mul_of_nonneg_right (div_le_div_of_nonneg_right hn (le_of_lt hs)) hp
theorem return_monotone_target (t₁ t₂ p d : ℚ) (ht : t₁≤t₂) (hp : 0<p) :
    totalReturn t₁ p d ≤ totalReturn t₂ p d := by
  have h : (t₁+d)/p ≤ (t₂+d)/p :=
    div_le_div_of_nonneg_right (by linarith : t₁+d≤t₂+d) (le_of_lt hp)
  dsimp [totalReturn]; linarith
theorem buy_iff_price_hurdle (t p d h : ℚ) (hp : 0<p) :
    h < totalReturn t p d ↔ p*(1+h/100)<t+d := by
  unfold totalReturn
  constructor
  · intro hx
    have hd : 1+h/100 < (t+d)/p := by linarith
    have hm := (lt_div_iff₀ hp).mp hd
    nlinarith
  · intro hx
    have hd : 1+h/100 < (t+d)/p := (lt_div_iff₀ hp).mpr (by nlinarith)
    linarith

/-- End-to-end theorem, not a set of disconnected single-step calculations. -/
theorem opportunity_to_return_monotone (m : Inputs) (o₁ o₂ : ℚ)
    (ho : o₁≤o₂) (hf : 0≤m.funding) (hr : 0≤m.readiness) (hp : 0≤m.pricing)
    (hm : 0≤m.netMargin) (hw : m.priorWeight≤1) (hs : 0<m.dilutedShares)
    (hpe : 0≤m.pe) (hq : 0<m.referencePrice) (cap : CapClass) (months : Nat) :
    (compute {m with opportunity:=o₁} cap months).expectedReturn ≤
    (compute {m with opportunity:=o₂} cap months).expectedReturn := by
  exact return_monotone_target _ _ _ _
    (target_monotone_profit _ _ _ _
      (calendar_bridge_monotone _ _ _ _
        (profit_monotone_fixed_margin _ _ _
          (opportunity_monotone _ _ _ _ _ _ ho hf hr hp) hm) hw) hs hpe) hq

theorem funding_to_return_monotone (m : Inputs) (f₁ f₂ : ℚ)
    (ho : 0≤m.opportunity) (hc : 0≤m.capacity) (hf : f₁≤f₂)
    (hr : 0≤m.readiness) (hp : 0≤m.pricing) (hm : 0≤m.netMargin)
    (hw : m.priorWeight≤1) (hs : 0<m.dilutedShares) (hpe : 0≤m.pe)
    (hq : 0<m.referencePrice) (cap : CapClass) (months : Nat) :
    (compute {m with funding:=f₁} cap months).expectedReturn ≤
    (compute {m with funding:=f₂} cap months).expectedReturn := by
  exact return_monotone_target _ _ _ _
    (target_monotone_profit _ _ _ _
      (calendar_bridge_monotone _ _ _ _
        (profit_monotone_fixed_margin _ _ _
          (funding_monotone _ _ _ _ _ _ ho hc hf hr hp) hm) hw) hs hpe) hq

def fixedTargetPart (m : Inputs) : ℚ := m.priorWeight*m.priorProfit/m.dilutedShares*m.pe
def fundingTargetSlope (m : Inputs) : ℚ :=
  (1-m.priorWeight)*(min m.opportunity m.capacity*m.readiness*m.pricing*m.netMargin)/m.dilutedShares*m.pe
def fundingHurdle (m : Inputs) (threshold : ℚ) : Option ℚ :=
  if 0<fundingTargetSlope m then
    some ((m.referencePrice*(1+threshold/100)-m.dividend-fixedTargetPart m)/fundingTargetSlope m)
  else none
theorem funding_target_affine (m : Inputs) (f : ℚ) (cap : CapClass) (months : Nat) :
    (compute {m with funding:=f} cap months).target = fixedTargetPart m+fundingTargetSlope m*f := by
  unfold compute revenue profit periodProfit eps priceTarget fixedTargetPart fundingTargetSlope
  dsimp; ring
theorem funding_buy_iff (m : Inputs) (f threshold : ℚ) (cap : CapClass) (months : Nat)
    (hp : 0<m.referencePrice) (hb : 0<fundingTargetSlope m) :
    threshold<(compute {m with funding:=f} cap months).expectedReturn ↔
    (m.referencePrice*(1+threshold/100)-m.dividend-fixedTargetPart m)/fundingTargetSlope m < f := by
  change threshold<totalReturn (compute {m with funding:=f} cap months).target m.referencePrice m.dividend ↔ _
  rw [buy_iff_price_hurdle _ _ _ _ hp,funding_target_affine]
  rw [div_lt_iff₀ hb]
  constructor <;> intro h <;> nlinarith

theorem split_invariant_target (n s pe k : ℚ) (hk : k≠0) :
    priceTarget (eps n (s*k)) pe = priceTarget (eps n s) pe/k := by
  unfold priceTarget eps; field_simp
theorem split_invariant_return (t p d k : ℚ) (hk : k≠0) :
    totalReturn (t/k) (p/k) (d/k) = totalReturn t p d := by
  by_cases hp : p=0
  · simp [totalReturn,hp]
  · unfold totalReturn
    field_simp

inductive EPSOrigin where | businessDerived | targetInversion deriving DecidableEq
structure EPS (company period shareBasis : String) (currency : Currency) (origin : EPSOrigin) where
  value : ℚ
structure Multiple (company period shareBasis : String) (currency : Currency) where
  value : ℚ
def typedTarget {c p s : String} {u : Currency}
    (e : EPS c p s u .businessDerived) (m : Multiple c p s u) : ℚ := e.value*m.value

structure Comparison where
  computed : Trace
  reportedTarget : ℚ
  gap : ℚ
def compareReported (m : Inputs) (cap : CapClass) (months : Nat) (reported : ℚ) : Comparison :=
  ⟨compute m cap months,reported,(compute m cap months).target-reported⟩
theorem reported_target_cannot_change_forward_model (m : Inputs) (cap : CapClass)
    (months : Nat) (a b : ℚ) :
    (compareReported m cap months a).computed = (compareReported m cap months b).computed := rfl

inductive RobustRating where | buy | notBuy | unresolved deriving DecidableEq, Repr
def classifyRange (lower upper threshold : ℚ) : RobustRating :=
  if upper<lower then .unresolved else if threshold<lower then .buy
  else if upper≤threshold then .notBuy else .unresolved
theorem robust_buy_sound (lo hi threshold actual : ℚ) (hl : lo≤actual)
    (h : classifyRange lo hi threshold = .buy) : threshold<actual := by
  unfold classifyRange at h
  split at h
  · contradiction
  · split at h
    · rename_i ht; linarith
    · split at h <;> contradiction
theorem robust_not_buy_sound (lo hi threshold actual : ℚ) (hu : actual≤hi)
    (h : classifyRange lo hi threshold = .notBuy) : actual≤threshold := by
  unfold classifyRange at h
  split at h
  · contradiction
  · split at h
    · contradiction
    · split at h
      · rename_i ht; linarith
      · contradiction
theorem rating_threshold_strict (c : CapClass) :
    buyCriterion c 12 (buyThreshold c)=some false := by simp [buyCriterion]
theorem other_horizon_unknown (c : CapClass) (months : Nat) (r : ℚ) (h : months≠12) :
    buyCriterion c months r=none := by simp [buyCriterion,h]

end ResearchCore.InvestmentChain
