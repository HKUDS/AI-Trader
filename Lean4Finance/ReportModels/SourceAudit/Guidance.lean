module
public import ResearchCore.SourceAudit

@[expose] public section
set_option autoImplicit false
set_option maxHeartbeats 700000
namespace ReportModels.SourceAudit.Guidance
open ResearchCore.SourceAudit

theorem marginEffect (s p : ℚ) (hs : 0 < s) :
    revised p (52 : ℚ) / revised s (30 : ℚ) = p / s * (76 / 65 : ℚ) := by
  rw [margin_ratio _ _ _ _ hs (by decide +kernel)]
  have e : (1 + (52 : ℚ)/100)/(1 + (30 : ℚ)/100) = (76 / 65 : ℚ) := by decide +kernel
  rw [e]

theorem marginDirection (s p : ℚ) (hs : 0 < s) (hp : 0 < p) :
    p / s < revised p (52 : ℚ) / revised s (30 : ℚ) := by
  rw [marginEffect s p hs]
  linarith [div_pos hp hs]

theorem guidanceRange : Forced (fun v : ℚ =>
    (11 : ℚ)*(1-(2 : ℚ)/100) ≤ v ∧ v ≤ (11 : ℚ)*(1+(2 : ℚ)/100))
    (fun v => (36 / 5 : ℚ) < v) := by
  refine ⟨⟨(11 : ℚ),by decide +kernel⟩,?_⟩
  intro v h
  exact lt_of_lt_of_le (by decide +kernel : (36 / 5 : ℚ) < (11 : ℚ)*(1-(2 : ℚ)/100)) h.1

theorem upsideGap : OpenQuestion (fun r => 0 < r) (Improves (315 : ℚ) (440 : ℚ)) := by
  apply relative_gap _ _ (151 / 126 : ℚ) (67 / 42 : ℚ) <;> decide +kernel

theorem upsideCut (r : ℚ) : Improves (315 : ℚ) (440 : ℚ) r ↔ r < (88 / 63 : ℚ) := by
  rw [upside_iff _ _ _ (by decide +kernel : 0 < (315 : ℚ))]
  have h : (440 : ℚ) / (315 : ℚ) = (88 / 63 : ℚ) := by decide +kernel
  rw [h]

end ReportModels.SourceAudit.Guidance
