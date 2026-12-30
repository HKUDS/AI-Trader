module
public import ResearchCore.InvestmentChain

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.CompanyRevisions
open ResearchCore.InvestmentChain

/-- Revisions of estimates for the same fiscal period, in percentage points of the old level. -/
def factor (pct : ℚ) : ℚ := 1 + pct / 100
def marginFactor (salesPct profitPct : ℚ) : ℚ :=
  factor profitPct / factor salesPct

theorem margin_rises_iff (salesPct profitPct : ℚ) (hr : 0 < factor salesPct) :
    1 < marginFactor salesPct profitPct ↔ salesPct < profitPct := by
  unfold marginFactor
  rw [lt_div_iff₀ hr]
  unfold factor
  constructor <;> intro h <;> linarith

theorem margin_bridge (r n salesPct profitPct : ℚ) (hr : 0 < r)
    (hs : 0 < factor salesPct) :
    (n * factor profitPct) / (r * factor salesPct) =
      n / r * marginFactor salesPct profitPct := by
  unfold marginFactor
  field_simp

/-- Scaling only the next cash flow, holding the valuation date fixed.
    This is a terminal component, not a complete enterprise or per-share valuation. -/
def perpetuity (nextCash w g : ℚ) : Option ℚ :=
  if 0 ≤ nextCash ∧ -100 < g ∧ g < w then some (nextCash * 100 / (w-g)) else none

def reprice (profitPct oldW newW : ℚ) (oldG newG : Option ℚ) : Option ℚ := do
  let a ← oldG
  let b ← newG
  let before ← perpetuity 1 oldW a
  let after ← perpetuity (factor profitPct) newW b
  if 0 < before then some (after / before) else none

theorem missing_growth_blocks (p w v : ℚ) (g : Option ℚ) :
    reprice p w v none g = none ∧ reprice p w v g none = none := by
  cases g <;> simp [reprice]

theorem nonpositive_spread_rejected (c w g : ℚ) (h : w ≤ g) :
    perpetuity c w g = none := by simp [perpetuity,not_lt.mpr h]

def tvFactor (p w₀ w₁ g₀ g₁ : ℚ) : ℚ := factor p * (w₀-g₀) / (w₁-g₁)
theorem repricing_formula (p w₀ w₁ g₀ g₁ : ℚ)
    (hp : 0 ≤ factor p) (ho : -100 < g₀) (hn : -100 < g₁)
    (h₀ : g₀ < w₀) (h₁ : g₁ < w₁) :
    reprice p w₀ w₁ (some g₀) (some g₁) = some (tvFactor p w₀ w₁ g₀ g₁) := by
  have a : 0 < w₀-g₀ := by linarith
  have b : 0 < w₁-g₁ := by linarith
  have pos : 0 < (100:ℚ)/(w₀-g₀) := div_pos (by norm_num) a
  simp [reprice,perpetuity,hp,ho,hn,h₀,h₁,pos,tvFactor]
  <;> field_simp

theorem terminal_rises_iff (p w₀ w₁ g₀ g₁ : ℚ) (h₁ : g₁ < w₁) :
    1 < tvFactor p w₀ w₁ g₀ g₁ ↔ w₁-g₁ < factor p * (w₀-g₀) := by
  unfold tvFactor
  rw [lt_div_iff₀ (by linarith : 0 < w₁-g₁),one_mul]

theorem cost_increase_reduces_value (cash w₀ w₁ g : ℚ)
    (hc : 0 < cash) (hg : g < w₀) (hw : w₀ < w₁) :
    cash / (w₁-g) < cash / (w₀-g) := by
  exact div_lt_div_of_pos_left hc (by linarith) (by linarith)

theorem target_raise_can_reduce_upside :
    (100:ℚ)<120 ∧ totalReturn 120 115 0 < totalReturn 100 80 0 := by
  norm_num [totalReturn]

theorem higher_target_lower_upside_iff (t₀ t₁ p₀ p₁ : ℚ)
    (h₀ : 0 < p₀) (h₁ : 0 < p₁) :
    totalReturn t₁ p₁ 0 < totalReturn t₀ p₀ 0 ↔ t₁*p₀ < t₀*p₁ := by
  simp only [totalReturn,add_zero]
  rw [← div_lt_div_iff₀ h₁ h₀]
  constructor <;> intro h <;> linarith

/-- Full forward reconstruction requires independent book value, not target / P/B. -/
inductive Basis where | supplied | scenario | inverted deriving DecidableEq, Repr
structure Book (period : String) (basis : Basis) where
  value : ℚ
def strictPB {period : String} (book : Option (Book period .supplied)) (pb : ℚ) : Option ℚ :=
  match book with
  | none => none
  | some b => if 0 < b.value ∧ 0 < pb then some (b.value*pb) else none

theorem absent_book_blocks (period : String) (pb : ℚ) :
    strictPB (period:=period) none pb = none := rfl
def rolledBook (opening earned distribution other : ℚ) : ℚ :=
  opening + earned - distribution + other

theorem clean_surplus_bridge (book earned dividend other : ℚ) :
    rolledBook book earned dividend other + dividend - other = book + earned := by
  unfold rolledBook
  ring

theorem other_equity_changes_matter (b e d a z pb : ℚ) (h : a < z) (hp : 0 < pb) :
    rolledBook b e d a * pb < rolledBook b e d z * pb := by
  apply mul_lt_mul_of_pos_right _ hp
  unfold rolledBook
  linarith

theorem book_hurdle_iff (book pb spot dividend threshold : ℚ) (hp : 0 < pb) (hs : 0 < spot) :
    threshold < totalReturn (book*pb) spot dividend ↔
    (spot*(1+threshold/100)-dividend)/pb < book := by
  rw [buy_iff_price_hurdle _ _ _ _ hs,div_lt_iff₀ hp]
  constructor <;> intro h <;> linarith

theorem inversion_cannot_identify_book (a b pb : ℚ) (hp : 0 < pb) (h : a ≠ b) :
    a/pb*pb = a ∧ b/pb*pb = b ∧ a/pb ≠ b/pb := by
  have hn := ne_of_gt hp
  exact ⟨div_mul_cancel₀ a hn,div_mul_cancel₀ b hn,fun he => h (by
    simpa [div_mul_cancel₀ _ hn] using congrArg (fun x => x*pb) he)⟩

end ResearchCore.CompanyRevisions
