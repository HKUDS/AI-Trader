module
public import ResearchCore.InvestmentChain

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.Thesis
open ResearchCore.InvestmentChain

/-- A change from an explicitly named reference forecast. Volumes are valued at
    the reference price. A write-down is incremental and enters cost just once. -/
structure Ops where
  sales0 : ℚ
  net0 : ℚ
  demand : ℚ
  capacity : ℚ
  funding : ℚ
  deployment : ℚ
  price : ℚ
  unitCost : ℚ
  ramp : ℚ
  saving : ℚ
  charge : ℚ
  tax : ℚ
  deriving Repr

structure Cash where
  addback : ℚ
  working : ℚ
  capex : ℚ
  deriving Repr

def delivered (o : Ops) := min o.demand o.capacity * o.funding * o.deployment
def sales (o : Ops) := o.sales0 + delivered o * o.price
def costChange (o : Ops) := delivered o * o.unitCost + o.charge
def grossChange (o : Ops) := sales o - o.sales0 - costChange o
def pretaxChange (o : Ops) := grossChange o - o.ramp + o.saving
def taxChange (o : Ops) := pretaxChange o * o.tax
def net (o : Ops) := o.net0 + pretaxChange o - taxChange o
def cfo (c : Cash) (profit : ℚ) := profit + c.addback - c.working
def fcf (c : Cash) (profit : ℚ) := cfo c profit - c.capex
def cashFor (o : Ops) (working capex : ℚ) : Cash := ⟨o.charge,working,capex⟩

theorem earnings_gain_iff (o : Ops) (ht : o.tax < 1) :
    o.net0 < net o ↔ o.ramp + o.charge < delivered o * (o.price-o.unitCost) + o.saving := by
  have h : net o - o.net0 =
      (delivered o*(o.price-o.unitCost)+o.saving-o.ramp-o.charge)*(1-o.tax) := by
    unfold net taxChange pretaxChange grossChange sales costChange
    ring
  rw [← sub_pos, h, mul_pos_iff_of_pos_right (sub_pos.mpr ht)]
  constructor <;> intro hx <;> linarith

theorem charge_effect (o : Ops) (delta : ℚ) :
    net {o with charge:=o.charge+delta} = net o - delta*(1-o.tax) := by
  unfold net taxChange pretaxChange grossChange sales costChange delivered
  dsimp
  ring

theorem noncash_effect (o : Ops) (delta wc k : ℚ) :
    let z := {o with charge:=o.charge+delta}
    fcf (cashFor z wc k) (net z) = fcf (cashFor o wc k) (net o) + delta*o.tax := by
  dsimp only
  rw [charge_effect]
  unfold fcf cfo cashFor
  dsimp
  ring

theorem cash_gain_iff (a b : Cash) (x y : ℚ) :
    fcf a x < fcf b y ↔
    b.working-a.working + (b.capex-a.capex) < y-x + (b.addback-a.addback) := by
  unfold fcf cfo
  constructor <;> intro h <;> linarith

/-- P/E and P/B valuations use profit. The discounted route uses a single
    explicit period, then a perpetuity. Rates here are fractions, not percentages. -/
inductive Route where
  | earnings (previous weight shares multiple : ℚ)
  | book (opening dividend other shares multiple : ℚ)
  | discounted (w g roll tailRatio shield debt shares : ℚ)
  deriving Repr

def discountedValue (flow w g roll tailRatio shield debt shares : ℚ) : ℚ :=
  let first := flow * roll
  let terminal := (flow-shield) * roll * tailRatio * (1+g) / (w-g)
  ((first + terminal) / (1+w) - debt) / shares

def value (r : Route) (c : Cash) (n : ℚ) : ℚ :=
  match r with
  | .earnings previous weight shares multiple =>
      (weight*previous+(1-weight)*n)/shares*multiple
  | .book opening dividend other shares multiple =>
      (opening + n/shares - dividend + other)*multiple
  | .discounted w g roll tailRatio shield debt shares =>
      discountedValue (fcf c n) w g roll tailRatio shield debt shares

def eligibleRoute : Route → Bool
  | .earnings _ w s m => decide (0 ≤ w ∧ w ≤ 1 ∧ 0 < s ∧ 0 < m)
  | .book _ _ _ s m => decide (0 < s ∧ 0 < m)
  | .discounted w g roll k _ _ s =>
      decide (-1 < g ∧ g < w ∧ 0 < roll ∧ 0 ≤ k ∧ 0 < s)

structure Case where
  ops : Ops
  working : ℚ
  capex : ℚ
  route : Route
  hurdle : ℚ
  deriving Repr

def cash (a : Case) := cashFor a.ops a.working a.capex
def target (a : Case) := value a.route (cash a) (net a.ops)
def beats (a : Case) := decide (a.hurdle < target a)
def valid (a : Case) : Bool :=
  let o := a.ops
  eligibleRoute a.route && (match a.route with | .discounted _ _ _ _ shield _ _ => decide (0 ≤ shield ∧ shield < fcf (cash a) (net o)) | _ => true) && decide (0 < o.sales0 ∧ 0 < o.net0 ∧ 0 ≤ o.demand ∧
    0 ≤ o.capacity ∧ 0 ≤ o.funding ∧ o.funding ≤ 1 ∧ 0 ≤ o.deployment ∧
    o.deployment ≤ 1 ∧ 0 < o.price ∧ 0 ≤ o.unitCost ∧ 0 ≤ o.ramp ∧
    0 ≤ o.saving ∧ 0 ≤ o.charge ∧ 0 ≤ o.tax ∧ o.tax < 1 ∧ 0 ≤ a.capex ∧
    0 < net o ∧ 0 < target a)
def checked (a : Case) := if valid a then some (beats a) else none

def zeroVolumeNet (o : Ops) := o.net0 + (o.saving-o.ramp-o.charge)*(1-o.tax)
def base (a : Case) := value a.route (cash a) (zeroVolumeNet a.ops)
def unitGain (o : Ops) := (o.price-o.unitCost)*(1-o.tax)
def slope (a : Case) :=
  value a.route (cash a) (unitGain a.ops) - value a.route (cash a) 0

theorem operating_identity (o : Ops) :
    net o = zeroVolumeNet o + unitGain o * delivered o := by
  unfold net taxChange pretaxChange grossChange costChange sales zeroVolumeNet unitGain
  ring

theorem route_affine (r : Route) (c : Cash) (n k x : ℚ) :
    value r c (n+k*x) = value r c n + (value r c k-value r c 0)*x := by
  cases r <;> simp only [value,discountedValue,fcf,cfo] <;> ring

theorem target_affine (a : Case) :
    target a = base a + slope a * delivered a.ops := by
  unfold target base slope
  rw [operating_identity,route_affine]

/-- A necessary and sufficient test covering rising, flat and falling responses. -/
def boundary (a : Case) : Prop :=
  (0 < slope a ∧ (a.hurdle-base a)/slope a < delivered a.ops) ∨
  (slope a = 0 ∧ a.hurdle < base a) ∨
  (slope a < 0 ∧ delivered a.ops < (a.hurdle-base a)/slope a)

theorem decision_iff (a : Case) : a.hurdle < target a ↔ boundary a := by
  rw [target_affine]
  unfold boundary
  rcases lt_trichotomy 0 (slope a) with h|h|h
  · simp only [h, ne_of_gt h, not_lt.mpr (le_of_lt h), div_lt_iff₀ h, true_and,
      false_and, or_false]
    rw [mul_comm (slope a)]
    constructor <;> intro hh <;> linarith
  · rw [← h]
    simp
  · simp only [h, ne_of_lt h, not_lt.mpr (le_of_lt h), lt_div_iff_of_neg h, true_and,
      false_and, false_or]
    rw [mul_comm (slope a)]
    constructor <;> intro hh <;> linarith

theorem guarded_iff (a : Case) : checked a = some true ↔ valid a = true ∧ boundary a := by
  by_cases h : valid a = true
  · simp [checked,beats,h,decision_iff]
  · simp [checked,h]

def required (a : Case) := (a.hurdle-base a)/slope a
theorem bottlenecks_iff (a : Case) (hs : 0 < slope a)
    (hq : 0 ≤ a.ops.funding * a.ops.deployment) :
    a.hurdle < target a ↔
    required a < a.ops.demand * (a.ops.funding*a.ops.deployment) ∧
    required a < a.ops.capacity * (a.ops.funding*a.ops.deployment) := by
  rw [target_affine]
  have h : a.hurdle < base a + slope a * delivered a.ops ↔ required a < delivered a.ops := by
    unfold required
    rw [div_lt_iff₀ hs,mul_comm (slope a)]
    constructor <;> intro hh <;> linarith
  rw [h]
  unfold delivered
  rw [mul_assoc]
  rcases le_total a.ops.demand a.ops.capacity with hdc|hcd
  · rw [min_eq_left hdc]
    exact ⟨fun h₁ => ⟨h₁,lt_of_lt_of_le h₁ (mul_le_mul_of_nonneg_right hdc hq)⟩,And.left⟩
  · rw [min_eq_right hcd]
    exact ⟨fun h₁ => ⟨lt_of_lt_of_le h₁ (mul_le_mul_of_nonneg_right hcd hq),h₁⟩,And.right⟩

/-- Optional mandate, expressed in percentage points. Missing policy or quote
    never silently selects another publisher's rating scheme. -/
structure Mandate where
  floor : ℚ
  ceiling : Option ℚ
  deriving Repr
def inBand (m : Mandate) (r : ℚ) : Bool :=
  decide (m.floor < r) && m.ceiling.all (fun upper => decide (r ≤ upper))
def assess (a : Case) (spot div : Option ℚ) (m : Option Mandate) : Option Bool := do
  let p ← spot
  let d ← div
  let rule ← m
  if valid a && decide (0 < p) then some (inBand rule (totalReturn (target a) p d)) else none

theorem no_policy (a : Case) (p d : Option ℚ) : assess a p d none = none := by
  cases p <;> cases d <;> simp [assess]
theorem no_price (a : Case) (d : Option ℚ) (rule : Option Mandate) :
    assess a none d rule = none := rfl

theorem interval_rating_iff (a : Case) (p d l u : ℚ) (hv : valid a = true) (hp : 0<p) :
    assess a (some p) (some d) (some ⟨l,some u⟩) = some true ↔
      p*(1+l/100) < target a+d ∧ target a+d ≤ p*(1+u/100) := by
  simp [assess,hv,hp,inBand,buy_iff_price_hurdle _ _ _ _ hp,
    show totalReturn (target a) p d ≤ u ↔ target a+d ≤ p*(1+u/100) from
      not_lt.symm.trans ((not_congr (buy_iff_price_hurdle _ _ _ _ hp)).trans not_lt)]

theorem buy_rating_iff (a : Case) (p d l : ℚ) (hv : valid a = true) (hp : 0<p) :
    assess a (some p) (some d) (some ⟨l,none⟩) = some true ↔
      p*(1+l/100) < target a+d := by
  simp [assess,hv,hp,inBand,buy_iff_price_hurdle _ _ _ _ hp]

structure Point where
  x1 : ℚ
  x2 : ℚ
  x3 : ℚ
  x4 : ℚ
  x5 : ℚ
  x6 : ℚ
  deriving Repr, DecidableEq

def grid (a b c d e f : List ℚ) : List Point := do
  let x1 ← a
  let x2 ← b
  let x3 ← c
  let x4 ← d
  let x5 ← e
  let x6 ← f
  pure ⟨x1,x2,x3,x4,x5,x6⟩

def changed (b p : Point) : Nat :=
  [b.x1 != p.x1, b.x2 != p.x2, b.x3 != p.x3, b.x4 != p.x4,
   b.x5 != p.x5, b.x6 != p.x6].count true

def flip (a b : Case) : Bool := valid a && valid b && (beats a != beats b)

theorem flip_iff (a b : Case) :
    flip a b = true ↔ valid a = true ∧ valid b = true ∧ ¬ (boundary a ↔ boundary b) := by
  unfold flip beats
  simp [Bool.and_eq_true, ← decision_iff, and_assoc]

def search (make : Point → Case) (ref : Point) (points : List Point) :=
  points.filter (fun p => flip (make ref) (make p))

theorem search_exact (make : Point → Case) (ref p : Point) (points : List Point) :
    p ∈ search make ref points ↔ p ∈ points ∧ valid (make ref) = true ∧
    valid (make p) = true ∧ ¬ (boundary (make ref) ↔ boundary (make p)) := by
  simp only [search,List.mem_filter,flip_iff]

theorem equality_is_not_a_pass (a : Case) (h : target a = a.hurdle) :
    beats a = false := by simp [beats,h]

theorem target_cut_iff (a : Case) (x : ℚ) (h : 0 < slope a) :
    x < target a ↔ (x-base a)/slope a < delivered a.ops := by
  rw [target_affine, div_lt_iff₀ h, mul_comm (slope a)]
  constructor <;> intro hx <;> linarith

theorem no_cash_double_count (o : Ops) (wc k : ℚ) :
    fcf (cashFor o wc k) (net o) - fcf ⟨0,wc,k⟩ (net o) = o.charge := by
  unfold fcf cfo cashFor
  dsimp
  ring

theorem discounted_iff (flow w g roll k shield debt shares hurdle : ℚ)
    (hg : -1 < g) (hw : g < w) (hs : 0 < shares) :
    hurdle < discountedValue flow w g roll k shield debt shares ↔
      (hurdle*shares+debt)*(1+w)*(w-g) <
        flow*roll*(w-g) + (flow-shield)*roll*k*(1+g) := by
  have hp : 0 < 1+w := by linarith
  have hd : 0 < w-g := by linarith
  unfold discountedValue
  dsimp only
  rw [lt_div_iff₀ hs, lt_sub_iff_add_lt, lt_div_iff₀ hp]
  rw [← sub_lt_iff_lt_add', lt_div_iff₀ hd]
  constructor <;> intro h <;> linarith

theorem working_capital_iff (flow wc w g roll k shield debt shares hurdle : ℚ)
    (hg : -1 < g) (hw : g < w) (hs : 0 < shares) (hr : 0 < roll) (hk : 0 ≤ k) :
    hurdle < discountedValue (flow-wc) w g roll k shield debt shares ↔
    wc < flow - ((hurdle*shares+debt)*(1+w)*(w-g) + shield*roll*k*(1+g)) /
      (roll*((w-g)+k*(1+g))) := by
  have hp : 0 < roll*((w-g)+k*(1+g)) :=
    mul_pos hr (add_pos_of_pos_of_nonneg (by linarith) (mul_nonneg hk (by linarith)))
  rw [discounted_iff _ _ _ _ _ _ _ _ _ hg hw hs, lt_sub_comm, div_lt_iff₀ hp]
  constructor <;> intro h <;> linarith

def premise (down flat : Bool) (a : Case) : Bool :=
  (if flat then decide (sales a.ops = a.ops.sales0) else decide (a.ops.sales0 < sales a.ops)) &&
  (if down then decide (net a.ops < a.ops.net0) else decide (a.ops.net0 < net a.ops))

def constrained (make : Point → Case) (b : Point) (down flat : Bool) (points : List Point) :=
  (search make b points).filter (fun p => premise down flat (make p))

theorem constrained_exact (make : Point → Case) (b p : Point) (down flat : Bool) (points : List Point) :
    p ∈ constrained make b down flat points ↔ p ∈ points ∧ valid (make b) = true ∧
      valid (make p) = true ∧ ¬ (boundary (make b) ↔ boundary (make p)) ∧
      premise down flat (make p) = true := by
  simp only [constrained,List.mem_filter,search_exact,and_assoc]

def changesBand (a b : Case) (p d l u : ℚ) : Prop :=
  ¬ (assess a (some p) (some d) (some ⟨l,some u⟩) = some true ↔
     assess b (some p) (some d) (some ⟨l,some u⟩) = some true)

def priceIn (t p d l u : ℚ) : Prop :=
  p*(1+l/100) < t+d ∧ t+d ≤ p*(1+u/100)

theorem changes_band_iff (a b : Case) (p d l u : ℚ) (ha : valid a = true)
    (hb : valid b = true) (hp : 0 < p) :
    changesBand a b p d l u ↔
    (priceIn (target a) p d l u ∧ ¬priceIn (target b) p d l u) ∨
    (priceIn (target b) p d l u ∧ ¬priceIn (target a) p d l u) := by
  unfold changesBand
  rw [interval_rating_iff _ _ _ _ _ ha hp, interval_rating_iff _ _ _ _ _ hb hp]
  change (¬ (priceIn (target a) p d l u ↔ priceIn (target b) p d l u)) ↔ _
  by_cases h : priceIn (target a) p d l u <;> simp [h]

def changesFloor (a b : Case) (p d l : ℚ) : Prop :=
  ¬ (assess a (some p) (some d) (some ⟨l,none⟩) = some true ↔
     assess b (some p) (some d) (some ⟨l,none⟩) = some true)

theorem changes_floor_iff (a b : Case) (p d l : ℚ) (ha : valid a = true)
    (hb : valid b = true) (hp : 0 < p) :
    changesFloor a b p d l ↔
      min (target a) (target b) ≤ p*(1+l/100)-d ∧
      p*(1+l/100)-d < max (target a) (target b) := by
  unfold changesFloor
  rw [buy_rating_iff _ _ _ _ ha hp, buy_rating_iff _ _ _ _ hb hp, min_le_iff,lt_max_iff]
  constructor
  · intro h
    constructor
    · by_contra hbad
      push Not at hbad
      exact h (iff_of_true (by linarith) (by linarith))
    · by_contra hbad
      push Not at hbad
      exact h (iff_of_false (by linarith) (by linarith))
  · rintro ⟨h₁,h₂⟩ h
    rcases h₁ with ha' | hb' <;> rcases h₂ with h₁' | h₂'
    · linarith
    · have := h.mpr (by linarith)
      linarith
    · have := h.mp (by linarith)
      linarith
    · linarith

theorem invalid_route_blocked (a : Case) (h : eligibleRoute a.route = false) :
    checked a = none := by simp [checked,valid,h]

end ResearchCore.Thesis
