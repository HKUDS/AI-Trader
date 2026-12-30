module
public import ResearchCore.SourceAudit

@[expose] public section
set_option autoImplicit false
set_option maxHeartbeats 700000
namespace ReportModels.SourceAudit.Inventory
open ResearchCore.SourceAudit

theorem marginEffect (sales old new : ℚ) (hs : 0 < sales) (hc : new < old) :
    new / sales < old / sales := flat_sales_lower_margin _ _ _ hs hc

theorem attainment (s p : ℚ) (hs : 0 < s) :
    (p * (18 : ℚ)/100) / (s * (21 : ℚ)/100) = p/s * (6 / 7 : ℚ) := by
  field_simp
  ring

theorem discountChange (cash : ℚ) (h : 0 < cash) :
    cash / (1+(79 / 10 : ℚ)/100) < cash / (1+(15 / 2 : ℚ)/100) := by
  exact div_lt_div_of_pos_left h (by decide +kernel) (by decide +kernel)

theorem upsideGap : OpenQuestion (fun r => 0 < r) (Improves (130 : ℚ) (145 : ℚ)) := by
  apply relative_gap _ _ (55 / 52 : ℚ) (61 / 52 : ℚ) <;> decide +kernel

theorem upsideCut (r : ℚ) : Improves (130 : ℚ) (145 : ℚ) r ↔ r < (29 / 26 : ℚ) := by
  rw [upside_iff _ _ _ (by decide +kernel : 0 < (130 : ℚ))]
  have h : (145 : ℚ) / (130 : ℚ) = (29 / 26 : ℚ) := by decide +kernel
  rw [h]

end ReportModels.SourceAudit.Inventory
