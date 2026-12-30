import ResearchCore.Finance
import Mathlib.Tactic.Ring

/-!
# Forward multiples under a common forward EPS

Scope note: the motivating source is an equity research report that quotes several
earnings multiples (a trailing multiple, a fiscal-year multiple, a forward
twelve-month multiple and a price-target multiple). A multiple is only comparable
with another multiple when both are built from the same earnings window, the same
share basis and the same price date; the source mixes these bases, so nothing here
certifies that its published figures are mutually comparable.

Units. `price` is currency per share, `eps` is currency per share over one stated
forward window, and `multiple` is dimensionless. All quantities are exact
rationals, so equality is exact equality: printed multiples are usually rounded,
and rounded inputs will generally fail the consistency test below rather than
pass it approximately.
-/

namespace ResearchExtensions.ForwardMultiple

/-- A price `p` and an earnings multiple `m` are consistent with forward EPS `e`
when the price is the multiple applied to that EPS. `e` carries a stated forward
window and share basis that this definition does not track. -/
def OnCommonEps (p m e : ℚ) : Prop := p = m * e

/-- Two `(price, multiple)` pairs share one forward EPS assumption. -/
def CommonForwardEps (p₁ p₂ m₁ m₂ e : ℚ) : Prop :=
  OnCommonEps p₁ m₁ e ∧ OnCommonEps p₂ m₂ e

/-- Under a common forward EPS, the two prices and the two multiples satisfy the
cross-multiplied identity `p₁ * m₂ = p₂ * m₁`. No sign hypothesis is needed,
because the common factor `e` cancels. -/
theorem cross_multiple_eq {p₁ p₂ m₁ m₂ e : ℚ}
    (h : CommonForwardEps p₁ p₂ m₁ m₂ e) :
    p₁ * m₂ = p₂ * m₁ := by
  rw [h.1, h.2]
  ring

/-- Exact-arithmetic check: if the cross-multiplied identity fails, then no
common forward EPS can reconcile the two pairs, whatever its value or window.
This is the reusable rejection condition; it does not tell which figure is wrong. -/
theorem no_common_eps_of_cross_ne {p₁ p₂ m₁ m₂ e : ℚ}
    (hne : p₁ * m₂ ≠ p₂ * m₁) : ¬ CommonForwardEps p₁ p₂ m₁ m₂ e :=
  fun h => hne (cross_multiple_eq h)

/-- With a nonnegative common EPS, the multiple ordering carries over to the
prices: the higher multiple implies the higher price. -/
theorem price_le_of_multiple_le {p₁ p₂ m₁ m₂ e : ℚ}
    (h : CommonForwardEps p₁ p₂ m₁ m₂ e) (he : 0 ≤ e) (hm : m₁ ≤ m₂) :
    p₁ ≤ p₂ := by
  rw [h.1, h.2]
  exact mul_le_mul_of_nonneg_right hm he

/-- The same statement for a strictly positive common EPS, the usual case for a
profit-making forward estimate. -/
theorem price_le_of_multiple_le_of_pos {p₁ p₂ m₁ m₂ e : ℚ}
    (h : CommonForwardEps p₁ p₂ m₁ m₂ e) (he : 0 < e) (hm : m₁ ≤ m₂) :
    p₁ ≤ p₂ :=
  price_le_of_multiple_le h (le_of_lt he) hm

end ResearchExtensions.ForwardMultiple
