module

public import Mathlib.Basic.Real.Basic
public import Mathlib.Tactic.NormNum
public import Mathlib.Tactic.Linarith

@[expose] public section

set_option autoImplicit false

namespace FinLean

/- Synthetic financial examples. Inputs are model assumptions, not verified
   company observations. Shares are revenue shares in the same market. -/

def revenueGrowth (marketGrowth oldShare newShare : ℚ) : ℚ :=
  (1 + marketGrowth) * newShare / oldShare - 1

theorem forecast_growth :
    revenueGrowth (3 / 10) (4 / 5) (3 / 4) = 7 / 32 := by
  norm_num [revenueGrowth]

theorem corrected_forecast_growth :
    revenueGrowth (1 / 5) (4 / 5) (7 / 10) = 1 / 20 := by
  norm_num [revenueGrowth]

/- Given a positive initial market and positive market-growth factor, compare
   future revenue with initial revenue. This does not assert the assumptions
   will hold in the real market. -/
theorem revenue_growth_threshold
    (market₀ growth share₀ share₁ : ℝ)
    (hmarket : 0 < market₀) (hgrowth : 0 < 1 + growth) :
    market₀ * share₀ < (market₀ * (1 + growth)) * share₁ ↔
      share₀ / (1 + growth) < share₁ := by
  rw [mul_assoc, mul_lt_mul_iff_right₀ hmarket, div_lt_iff₀ hgrowth,
    mul_comm share₁ (1 + growth)]

theorem example_break_even_threshold (newShare : ℚ) :
    (4 / 5 : ℚ) < (1 + 3 / 10) * newShare ↔ (8 / 13 : ℚ) < newShare := by
  constructor <;> intro h <;> linarith

def eps (netIncome shares : ℚ) : ℚ := netIncome / shares

/- Higher income can coexist with lower EPS when the share count increases. -/
theorem dilution_counterexample :
    (100 : ℚ) < 120 ∧ eps 120 150 < eps 100 100 := by
  norm_num [eps]

end FinLean
