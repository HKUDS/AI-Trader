module
public import ResearchCore.MetricPolicy
public import ResearchCore.Thesis

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.ReportRoutes
open ResearchCore.Thesis

inductive Issue where
  | mayFYApr27 | guidanceFY24 | blackwellFY26 | inventoryFY26 | rollFY27
inductive Measure where
  | salesChange | profitChange | book | price | percent | multiple | cash | wacc | growth
inductive Precision where
  | displayed | approximate | scenario
structure Input (report : Issue) (kind : Measure) (status : Precision) where
  value : ℚ
  source : String

variable {r : Issue}
def impliedMargin (s : Input r .salesChange .displayed)
    (p : Input r .profitChange .displayed) : Option ℚ :=
  if -100 < s.value then some ((100+p.value)/(100+s.value)) else none

def bookPrice (v : Input .mayFYApr27 .book .scenario)
    (m : Input .mayFYApr27 .multiple .displayed) : ℚ := v.value * m.value

/-- A report-specific rule is required. The four public notes lack the policy. -/
def buyCut (i : Issue) (small : Bool) : Option ℚ :=
  match i with
  | .mayFYApr27 => some (if small then 15 else 10)
  | _ => none

def classify (i : Issue) (p t d : ℚ) (small : Bool) : Option Bool := do
  let h ← buyCut i small
  if 0 < p then some (decide (p*(1+h/100)<t+d)) else none

theorem missing_mandate (i : Issue) (h : i ≠ .mayFYApr27) (p t d : ℚ) (small : Bool) :
    classify i p t d small = none := by
  cases i <;> first | contradiction | rfl

/-- A sufficient route is an operational reconstruction or direct independent
    measurement of the intermediate variable, subject to downstream bridges. -/
structure Coverage where
  demand : Prop
  conversion : Prop
  execution : Prop
  adjustment : Prop
  independent : Prop
  transfer : Prop
  valuation : Prop
  quote : Prop
  policy : Prop

def operational (s : Coverage) := s.demand ∧ s.conversion ∧ s.execution ∧ s.adjustment
def valued (s : Coverage) := (operational s ∨ s.independent) ∧ s.transfer ∧ s.valuation
def assessable (s : Coverage) := valued s ∧ s.quote ∧ s.policy

theorem routes (s : Coverage) :
    assessable s ↔ (s.transfer ∧ s.valuation ∧ s.quote ∧ s.policy) ∧
        (s.independent ∨ operational s) := by
  constructor
  · rintro ⟨⟨o,t,v⟩,q,p⟩
    exact ⟨⟨t,v,q,p⟩,o.symm⟩
  · rintro ⟨⟨t,v,q,p⟩,o⟩
    exact ⟨⟨o.symm,t,v⟩,q,p⟩

theorem no_policy_no_rating (s : Coverage) (h : ¬ s.policy) : ¬ assessable s :=
  fun a => h a.2.2

/-- Invert the calibrated operations, including the one-off amount only once. -/
theorem profit_revision_iff (o : Ops) (pct : ℚ) (tax : o.tax < 1) :
    o.net0 * (1 + pct/100) ≤ net o ↔
    o.net0 * (pct/100) / (1-o.tax) ≤
      delivered o * (o.price-o.unitCost) + o.saving - o.ramp - o.charge := by
  rw [div_le_iff₀ (sub_pos.mpr tax)]
  unfold net taxChange pretaxChange grossChange sales costChange
  constructor <;> intro h <;> linarith

theorem orders_for_sales (o : Ops) (delta : ℚ) (price : 0 < o.price)
    (fill : 0 < o.funding*o.deployment) :
    o.sales0+delta ≤ sales o ↔ delta/o.price/(o.funding*o.deployment) ≤ o.demand ∧
        delta/o.price/(o.funding*o.deployment) ≤ o.capacity := by
  rw [← le_min_iff,div_le_iff₀ fill,div_le_iff₀ price]
  unfold sales delivered
  rw [← mul_assoc]
  constructor <;> intro h <;> linarith

/-- For a conditional perpetuity comparison, x is the ratio of next-period
    distributable cash. A roll effect must be included explicitly in x. -/
def terminalRatio (x oldSpread newSpread : ℚ) := x * oldSpread / newSpread

theorem cash_needed (x oldSpread newSpread goal : ℚ) (h0 : 0 < oldSpread)
    (h1 : 0 < newSpread) :
    goal < terminalRatio x oldSpread newSpread ↔ goal * newSpread / oldSpread < x := by
  unfold terminalRatio
  rw [lt_div_iff₀ h1,div_lt_iff₀ h0]

theorem unknown_cash (oldSpread newSpread goal : ℚ)
    (h0 : 0 < oldSpread) (h1 : 0 < newSpread) (hg : 0 < goal) :
    ResearchCore.SourceAudit.OpenQuestion (fun x => 0 < x)
      (fun x => goal < terminalRatio x oldSpread newSpread) := by
  let k := goal * newSpread / oldSpread
  have hk : 0 < k := div_pos (mul_pos hg h1) h0
  exact ⟨⟨k+k,add_pos hk hk,(cash_needed _ _ _ _ h0 h1).mpr (lt_add_of_pos_right k hk)⟩,
    ⟨k/2,half_pos hk,fun h => (not_lt_of_ge (half_lt_self hk).le) ((cash_needed _ _ _ _ h0 h1).mp h)⟩⟩

theorem rising_wacc (x oldW newW g : ℚ) (h : oldW < newW) (hg : g < oldW)
    (hx' : x ≤ 1) :
    terminalRatio x (oldW-g) (newW-g) < 1 := by
  unfold terminalRatio
  rw [div_lt_iff₀ (by linarith : 0 < newW-g)]
  nlinarith

end ResearchCore.ReportRoutes
