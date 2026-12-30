module
public import ResearchCore.Finance
public import Mathlib.Tactic.Linarith

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.Revisions
open ResearchCore.Finance

structure Revision (context : Context) (role : EpistemicRole) where
  deltaPercent : ℚ
  sourceAnchor : String

def multiplier (deltaPercent : ℚ) : ℚ := 1 + deltaPercent / 100
def relativeFactor (denominatorChange numeratorChange : ℚ) : ℚ :=
  multiplier numeratorChange / multiplier denominatorChange
def factorChangePercent (factor : ℚ) : ℚ := 100 * (factor - 1)

def checkedRelativeFactor (denominatorChange numeratorChange : ℚ) : Option ℚ :=
  if -100 < denominatorChange then some (relativeFactor denominatorChange numeratorChange) else none

def marginFactorTyped {a b : Context} {role : EpistemicRole}
    (revenue : Revision a role) (profit : Revision b role) (_same : SameRatioContext a b) : Option ℚ :=
  checkedRelativeFactor revenue.deltaPercent profit.deltaPercent

theorem margin_revision_identity (profit revenue revenueChange profitChange : ℚ) :
    profit * multiplier profitChange / (revenue * multiplier revenueChange) =
      (profit / revenue) * relativeFactor revenueChange profitChange := by
  exact mul_div_mul_comm profit (multiplier profitChange) revenue (multiplier revenueChange)

theorem positive_margin_increases (oldMargin factor : ℚ) (hm : 0 < oldMargin) (hf : 1 < factor) :
    oldMargin < oldMargin * factor := by nlinarith

theorem positive_margin_decreases (oldMargin factor : ℚ) (hm : 0 < oldMargin) (hf : factor < 1) :
    oldMargin * factor < oldMargin := by nlinarith

theorem zero_revenue_multiplier_rejected (profitChange : ℚ) :
    checkedRelativeFactor (-100) profitChange = none := by norm_num [checkedRelativeFactor]

def targetChangePercent (oldTarget newTarget : ℚ) : Option ℚ :=
  if 0 < oldTarget then some (growthPercent oldTarget newTarget) else none

def percentagePointChange (oldRate newRate : ℚ) : ℚ := newRate - oldRate
def basisPointChange (oldRate newRate : ℚ) : ℚ := 100 * percentagePointChange oldRate newRate

def valuationDiscount (current reference : ℚ) : Option ℚ :=
  if 0 < reference then some (100 * (1 - current / reference)) else none

theorem nonpositive_target_rejected (oldTarget newTarget : ℚ) (h : oldTarget ≤ 0) :
    targetChangePercent oldTarget newTarget = none := by simp [targetChangePercent, not_lt.mpr h]

theorem nonpositive_reference_rejected (current reference : ℚ) (h : reference ≤ 0) :
    valuationDiscount current reference = none := by simp [valuationDiscount, not_lt.mpr h]

end ResearchCore.Revisions
