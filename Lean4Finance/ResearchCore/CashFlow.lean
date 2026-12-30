module
public import ResearchCore.Finance

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.CashFlow

/- Cash flows are equally spaced. The first value occurs at t=0.
   Currency and interval interpretation are supplied by the caller's context. -/
def npv (rate : ℚ) : List ℚ → ℚ
  | [] => 0
  | cash :: rest => cash + npv rate rest / (1 + rate)

def checkedNpv (rate : ℚ) (flows : List ℚ) : Option ℚ :=
  if -1 < rate then some (npv rate flows) else none

def endPeriodPV (rate : ℚ) (flows : List ℚ) : Option ℚ :=
  checkedNpv rate (0 :: flows)

def terminalValue (lastCash growth discount : ℚ) : Option ℚ :=
  if -1 < growth ∧ growth < discount then
    some (lastCash * (1 + growth) / (discount - growth)) else none

def equityPerShare (enterpriseValue debt cash shares : ℚ) : Option ℚ :=
  if 0 < shares then some ((enterpriseValue - debt + cash) / shares) else none

theorem npv_empty (r : ℚ) : npv r [] = 0 := rfl

theorem npv_scale (r k : ℚ) (flows : List ℚ) :
    npv r (flows.map (fun x => k * x)) = k * npv r flows := by
  induction flows with
  | nil => simp [npv]
  | cons x xs ih => simp [npv, ih, mul_add, mul_div_assoc]

theorem checkedNpv_sound (r result : ℚ) (flows : List ℚ)
    (h : checkedNpv r flows = some result) : -1 < r ∧ result = npv r flows := by
  by_cases hr : -1 < r
  · simp [checkedNpv, hr] at h
    exact ⟨hr, h.symm⟩
  · simp [checkedNpv, hr] at h

theorem invalid_discount_rejected (flows : List ℚ) : checkedNpv (-1) flows = none := by
  norm_num [checkedNpv]

theorem equal_terminal_rates_rejected (cash r : ℚ) : terminalValue cash r r = none := by
  simp [terminalValue]

theorem nonpositive_shares_rejected (ev debt cash shares : ℚ) (h : shares ≤ 0) :
    equityPerShare ev debt cash shares = none := by
  have hn : ¬0 < shares := not_lt.mpr h
  simp [equityPerShare, hn]

/- A sum of percentages is meaningful here only under a declared rubric.
   It is not a general rule that growth and margins predict investment returns. -/
def meanPercent (values : List ℚ) : Option ℚ :=
  if values.isEmpty then none else some (values.sum / values.length)

def rubricScore (meanGrowth margin : ℚ) : ℚ := meanGrowth + margin

theorem empty_mean_rejected : meanPercent [] = none := by simp [meanPercent]

end ResearchCore.CashFlow
