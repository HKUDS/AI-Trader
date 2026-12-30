module
public import ResearchCore.SourceAudit

@[expose] public section
set_option autoImplicit false
set_option maxHeartbeats 700000
namespace ReportModels.SourceAudit.Blackwell
open ResearchCore.SourceAudit

theorem marginEffect (s p : ℚ) (hs : 0 < s) :
    revised p (-3 : ℚ) / revised s (5 : ℚ) = p / s * (97 / 105 : ℚ) := by
  rw [margin_ratio _ _ _ _ hs (by decide +kernel)]
  have e : (1 + (-3 : ℚ)/100)/(1 + (5 : ℚ)/100) = (97 / 105 : ℚ) := by decide +kernel
  rw [e]

theorem marginDirection (s p : ℚ) (hs : 0 < s) (hp : 0 < p) :
    p / s > revised p (-3 : ℚ) / revised s (5 : ℚ) := by
  rw [marginEffect s p hs]
  linarith [div_pos hp hs]

theorem rampCost (a b : ℚ) : a - b < 0 ↔ a < b := sub_neg

theorem discountChange (cash : ℚ) (h : 0 < cash) :
    cash / (1+(79 / 10 : ℚ)/100) < cash / (1+(34 / 5 : ℚ)/100) := by
  exact div_lt_div_of_pos_left h (by decide +kernel) (by decide +kernel)

theorem upsideGap : OpenQuestion (fun r => 0 < r) (Improves (160 : ℚ) (130 : ℚ)) := by
  apply relative_gap _ _ (13 / 32 : ℚ) (29 / 32 : ℚ) <;> decide +kernel

theorem upsideCut (r : ℚ) : Improves (160 : ℚ) (130 : ℚ) r ↔ r < (13 / 16 : ℚ) := by
  rw [upside_iff _ _ _ (by decide +kernel : 0 < (160 : ℚ))]
  have h : (130 : ℚ) / (160 : ℚ) = (13 / 16 : ℚ) := by decide +kernel
  rw [h]

end ReportModels.SourceAudit.Blackwell
