module
public import ResearchCore.SourceAudit

@[expose] public section
set_option autoImplicit false
set_option maxHeartbeats 700000
namespace ReportModels.SourceAudit.Roll
open ResearchCore.SourceAudit

theorem marginEffect (s p : ℚ) (hs : 0 < s) :
    revised p (4 : ℚ) / revised s (12 : ℚ) = p / s * (13 / 14 : ℚ) := by
  rw [margin_ratio _ _ _ _ hs (by decide +kernel)]
  have e : (1 + (4 : ℚ)/100)/(1 + (12 : ℚ)/100) = (13 / 14 : ℚ) := by decide +kernel
  rw [e]

theorem marginDirection (s p : ℚ) (hs : 0 < s) (hp : 0 < p) :
    p / s > revised p (4 : ℚ) / revised s (12 : ℚ) := by
  rw [marginEffect s p hs]
  linarith [div_pos hp hs]

theorem peerDiscount : Feasible ⟨(28 : ℚ), (24 : ℚ), (87 / 100 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 200 : ℚ)⟩ := by
  exact ⟨(336081 / 12110 : ℚ), (3863 / 160 : ℚ), (1211 / 1392 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩

theorem spread : 0 < (15 / 2 : ℚ) - (9 / 2 : ℚ) ∧ (15 / 2 : ℚ) - (9 / 2 : ℚ) < (15 / 2 : ℚ) - (21 / 5 : ℚ) := by
  decide +kernel

theorem upsideGap : OpenQuestion (fun r => 0 < r) (Improves (200 : ℚ) (220 : ℚ)) := by
  apply relative_gap _ _ (21 / 20 : ℚ) (23 / 20 : ℚ) <;> decide +kernel

theorem upsideCut (r : ℚ) : Improves (200 : ℚ) (220 : ℚ) r ↔ r < (11 / 10 : ℚ) := by
  rw [upside_iff _ _ _ (by decide +kernel : 0 < (200 : ℚ))]
  have h : (220 : ℚ) / (200 : ℚ) = (11 / 10 : ℚ) := by decide +kernel
  rw [h]

end ReportModels.SourceAudit.Roll
