module
public import ResearchCore.Finance
public import Mathlib.Tactic.Linarith

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.Strategy

inductive Side where
  | long | short
  deriving DecidableEq, Repr

/- Per-share reference price P&L; no execution, leverage or funding guarantee. -/
def grossPnl (side : Side) (entry exit : ℚ) : ℚ :=
  match side with | .long => exit-entry | .short => entry-exit

def referenceReturn (side : Side) (entry exit : ℚ) : Option ℚ :=
  if 0 < entry ∧ 0 ≤ exit then some (100 * grossPnl side entry exit / entry) else none

def rewardRisk (side : Side) (entry stop target : ℚ) : Option ℚ :=
  if 0 < entry ∧ 0 ≤ stop ∧ 0 ≤ target ∧ grossPnl side entry stop < 0 ∧ 0 < grossPnl side entry target then
    some (grossPnl side entry target / (-grossPnl side entry stop)) else none

def netPnl (side : Side) (entry exit costs : ℚ) : ℚ := grossPnl side entry exit - costs

theorem long_short_opposites (entry exit : ℚ) :
    grossPnl .short entry exit = -grossPnl .long entry exit := by simp [grossPnl, neg_sub]

theorem costs_do_not_improve_pnl (side : Side) (entry exit costs : ℚ) (h : 0 ≤ costs) :
    netPnl side entry exit costs ≤ grossPnl side entry exit := by unfold netPnl; linarith

theorem long_fill_below_stop_worse (entry stop fill : ℚ) (h : fill < stop) :
    grossPnl .long entry fill < grossPnl .long entry stop := by simp [grossPnl]; linarith

theorem short_fill_above_stop_worse (entry stop fill : ℚ) (h : stop < fill) :
    grossPnl .short entry fill < grossPnl .short entry stop := by simp [grossPnl]; linarith

theorem zero_entry_rejected (side : Side) (exit : ℚ) : referenceReturn side 0 exit = none := by simp [referenceReturn]

theorem negative_exit_rejected (side : Side) (entry exit : ℚ) (h : exit < 0) :
    referenceReturn side entry exit = none := by simp [referenceReturn, not_le.mpr h]

theorem zero_planned_risk_rejected (side : Side) (entry target : ℚ) :
    rewardRisk side entry entry target = none := by cases side <;> simp [rewardRisk,grossPnl]

def compoundPercent (first second : ℚ) : ℚ := 100*((1+first/100)*(1+second/100)-1)
def mixture (weight component remainder : ℚ) : ℚ := weight*component+(1-weight)*remainder

def impliedWeight (total component remainder : ℚ) : Option ℚ :=
  if component = remainder then none else some ((total-remainder)/(component-remainder))

theorem equal_component_returns_do_not_identify_weight (total r : ℚ) :
    impliedWeight total r r = none := by simp [impliedWeight]

theorem mixture_between (weight a b : ℚ) (hw0 : 0 ≤ weight) (hw1 : weight ≤ 1) (hab : a ≤ b) :
    a ≤ mixture weight a b ∧ mixture weight a b ≤ b := by
  unfold mixture
  have hA := mul_nonneg (sub_nonneg.mpr hw1) (sub_nonneg.mpr hab)
  have hB := mul_nonneg hw0 (sub_nonneg.mpr hab)
  constructor <;> nlinarith

end ResearchCore.Strategy
