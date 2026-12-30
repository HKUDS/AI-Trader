module
public import Mathlib.Basic.Real.Basic
public import Mathlib.Tactic.NormNum

@[expose] public section
set_option autoImplicit false

namespace ResearchCore.Finance

inductive Currency where
  | usd | sgd | cny
  deriving DecidableEq, Repr

inductive Scale where
  | one | million | billion | thousand
  deriving DecidableEq, Repr

inductive EpistemicRole where
  | sourceReportedHistorical | guidance | forecast | assumption
  deriving DecidableEq, Repr

/- The period and accounting labels remain verbatim when interpretation is
   unresolved. A typed quantity is a representation, not a proof of its truth. -/
structure Context where
  entity : String
  metric : String
  accountingBasis : String
  period : String
  currency : Currency
  scale : Scale
  deriving DecidableEq, Repr

structure Quantity (context : Context) (role : EpistemicRole) where
  value : ℚ
  sourceAnchor : String
  deriving Repr

def add {c : Context} {r : EpistemicRole} (a b : Quantity c r) : Quantity c r :=
  ⟨a.value + b.value, a.sourceAnchor ++ ";" ++ b.sourceAnchor⟩

def scaleFactor : Scale → ℚ
  | .one => 1
  | .million => 1000000
  | .billion => 1000000000
  | .thousand => 1000

def convertScale {c : Context} {r : EpistemicRole} (q : Quantity c r) (target : Scale) :
    Quantity {c with scale := target} r :=
  ⟨q.value * scaleFactor c.scale / scaleFactor target, q.sourceAnchor⟩

theorem convertScale_preserves_base_value {c : Context} {r : EpistemicRole}
    (q : Quantity c r) (target : Scale) :
    (convertScale q target).value * scaleFactor target = q.value * scaleFactor c.scale := by
  have h : scaleFactor target ≠ 0 := by cases target <;> norm_num [scaleFactor]
  simp [convertScale, div_mul_cancel₀ _ h]

/- Access to historical input cannot accept a forecast without an explicit
   re-interpretation outside this API. Such a re-interpretation needs review. -/
def historicalInput {c : Context} (q : Quantity c .sourceReportedHistorical) : ℚ := q.value

def growthPercent (previous current : ℚ) : ℚ := 100 * (current / previous - 1)
def ratioPercent (denominator numerator : ℚ) : ℚ := 100 * numerator / denominator
def Within (actual displayed tolerance : ℚ) : Prop := |actual - displayed| ≤ tolerance

/- A common executable rule. Unlike raw rational division, this entry point
   refuses a zero denominator and preserves the reason for rejection. -/
inductive RatioRule where
  | growth | share
  deriving DecidableEq, Repr

def evaluateRatio (rule : RatioRule) (denominator numerator : ℚ) : Option ℚ :=
  if denominator = 0 then none else
    some (match rule with
      | .growth => growthPercent denominator numerator
      | .share => ratioPercent denominator numerator)

/- Growth permits two periods but requires the same metric and measurement
   convention. A share permits two metrics within the same period/convention.
   The caller still owes the documented financial interpretation of the ratio. -/
def SameSeries (a b : Context) : Prop :=
  a.entity = b.entity ∧ a.metric = b.metric ∧ a.accountingBasis = b.accountingBasis ∧
  a.currency = b.currency ∧ a.scale = b.scale

def SameRatioContext (a b : Context) : Prop :=
  a.entity = b.entity ∧ a.period = b.period ∧ a.accountingBasis = b.accountingBasis ∧
  a.currency = b.currency ∧ a.scale = b.scale

instance (a b : Context) : Decidable (SameSeries a b) := by
  unfold SameSeries
  infer_instance

instance (a b : Context) : Decidable (SameRatioContext a b) := by
  unfold SameRatioContext
  infer_instance

def evaluateGrowthTyped {a b : Context} {ra rb : EpistemicRole}
    (previous : Quantity a ra) (current : Quantity b rb) (_compatible : SameSeries a b) : Option ℚ :=
  evaluateRatio .growth previous.value current.value

def evaluateShareTyped {a b : Context} {ra rb : EpistemicRole}
    (denominator : Quantity a ra) (numerator : Quantity b rb) (_compatible : SameRatioContext a b) : Option ℚ :=
  evaluateRatio .share denominator.value numerator.value

theorem zero_denominator_rejected (rule : RatioRule) (n : ℚ) :
    evaluateRatio rule 0 n = none := by simp [evaluateRatio]

theorem evaluate_growth_sound (d n result : ℚ)
    (h : evaluateRatio .growth d n = some result) :
    d ≠ 0 ∧ result = growthPercent d n := by
  by_cases hd : d = 0
  · simp [evaluateRatio, hd] at h
  · simp [evaluateRatio, hd] at h
    exact ⟨hd, h.symm⟩

theorem evaluate_share_sound (d n result : ℚ)
    (h : evaluateRatio .share d n = some result) :
    d ≠ 0 ∧ result = ratioPercent d n := by
  by_cases hd : d = 0
  · simp [evaluateRatio, hd] at h
  · simp [evaluateRatio, hd] at h
    exact ⟨hd, h.symm⟩

end ResearchCore.Finance
