module
public import ResearchCore.SourceAudit

@[expose] public section
set_option autoImplicit false
set_option maxHeartbeats 700000
namespace ReportModels.SourceAudit.May
open ResearchCore.SourceAudit

theorem yoySales2027 : MinimalConflict ⟨(215938 : ℚ), (392144 : ℚ), (453 / 250 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel

theorem yoySales2027Restore : CorrectedFactor ⟨(215938 : ℚ), (392144 : ℚ), (453 / 250 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ ((392144 : ℚ) / (215938 : ℚ)) := by
  apply restore <;> decide +kernel

theorem yoyGrossProfit2027 : MinimalConflict ⟨(153994 : ℚ), (294571 : ℚ), (473 / 250 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel

theorem yoyGrossProfit2027Restore : CorrectedFactor ⟨(153994 : ℚ), (294571 : ℚ), (473 / 250 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ ((294571 : ℚ) / (153994 : ℚ)) := by
  apply restore <;> decide +kernel

theorem yoyEBITDA2027 : MinimalConflict ⟨(140141 : ℚ), (263636 : ℚ), (469 / 250 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel

theorem yoyEBITDA2027Restore : CorrectedFactor ⟨(140141 : ℚ), (263636 : ℚ), (469 / 250 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ ((263636 : ℚ) / (140141 : ℚ)) := by
  apply restore <;> decide +kernel

theorem yoyNetProfit2027 : MinimalConflict ⟨(116996 : ℚ), (217170 : ℚ), (37 / 20 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel

theorem yoyNetProfit2027Restore : CorrectedFactor ⟨(116996 : ℚ), (217170 : ℚ), (37 / 20 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ ((217170 : ℚ) / (116996 : ℚ)) := by
  apply restore <;> decide +kernel

theorem yoyFCF2027 : MinimalConflict ⟨(96677 : ℚ), (197713 : ℚ), (511 / 250 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel

theorem yoyFCF2027Restore : CorrectedFactor ⟨(96677 : ℚ), (197713 : ℚ), (511 / 250 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ ((197713 : ℚ) / (96677 : ℚ)) := by
  apply restore <;> decide +kernel

theorem yoyCAPEX2027 : MinimalConflict ⟨(6042 : ℚ), (8391 : ℚ), (691 / 500 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel

theorem yoyCAPEX2027Restore : CorrectedFactor ⟨(6042 : ℚ), (8391 : ℚ), (691 / 500 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ ((8391 : ℚ) / (6042 : ℚ)) := by
  apply restore <;> decide +kernel

theorem yoySales2026 : Feasible ⟨(130497 : ℚ), (215938 : ℚ), (331 / 200 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  exact ⟨(130497 : ℚ), (215938 : ℚ), (215938 / 130497 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩

theorem yoyGrossProfit2026 : Feasible ⟨(98505 : ℚ), (153994 : ℚ), (1563 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  exact ⟨(98505 : ℚ), (153994 : ℚ), (153994 / 98505 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩

theorem yoyEBITDA2026 : Feasible ⟨(88652 : ℚ), (140141 : ℚ), (1581 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  exact ⟨(88652 : ℚ), (140141 : ℚ), (140141 / 88652 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩

theorem yoyNetProfit2026 : Feasible ⟨(74266 : ℚ), (116996 : ℚ), (63 / 40 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  exact ⟨(74266 : ℚ), (116996 : ℚ), (58498 / 37133 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩

theorem yoyFCF2026 : Feasible ⟨(60853 : ℚ), (96677 : ℚ), (1589 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  exact ⟨(60853 : ℚ), (96677 : ℚ), (96677 / 60853 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩

theorem yoyCAPEX2026 : Feasible ⟨(3236 : ℚ), (6042 : ℚ), (1867 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  exact ⟨(3236 : ℚ), (6042 : ℚ), (3021 / 1618 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩

theorem yoySales2025 : Feasible ⟨(60922 : ℚ), (130497 : ℚ), (1071 / 500 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  exact ⟨(60922 : ℚ), (130497 : ℚ), (130497 / 60922 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩

theorem yoyGrossProfit2025 : Feasible ⟨(44958 : ℚ), (98505 : ℚ), (2191 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  exact ⟨(44958 : ℚ), (98505 : ℚ), (32835 / 14986 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩

theorem yoyEBITDA2025 : Feasible ⟨(38642 : ℚ), (88652 : ℚ), (1147 / 500 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  exact ⟨(38642 : ℚ), (88652 : ℚ), (44326 / 19321 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩

theorem yoyNetProfit2025 : Feasible ⟨(32312 : ℚ), (74266 : ℚ), (1149 / 500 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  exact ⟨(32312 : ℚ), (74266 : ℚ), (37133 / 16156 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩

theorem yoyFCF2025 : Feasible ⟨(27021 : ℚ), (60853 : ℚ), (563 / 250 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  exact ⟨(27021 : ℚ), (60853 : ℚ), (60853 / 27021 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩

theorem yoyCAPEX2025 : Feasible ⟨(1068 : ℚ), (3236 : ℚ), (303 / 100 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  exact ⟨(39220320000 / 36723599 : ℚ), (3236 : ℚ), (36723599 / 12120000 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩

theorem rateEBITDA2027 : MinimalConflict ⟨(392144 : ℚ), (263636 : ℚ), (67 / 100 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel

theorem rateEBITDA2027Restore : CorrectedFactor ⟨(392144 : ℚ), (263636 : ℚ), (67 / 100 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ ((263636 : ℚ) / (392144 : ℚ)) := by
  apply restore <;> decide +kernel

theorem rateNetProfit2027 : MinimalConflict ⟨(392144 : ℚ), (217170 : ℚ), (553 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel

theorem rateNetProfit2027Restore : CorrectedFactor ⟨(392144 : ℚ), (217170 : ℚ), (553 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ ((217170 : ℚ) / (392144 : ℚ)) := by
  apply restore <;> decide +kernel

theorem rateEBITDA2026 : Feasible ⟨(215938 : ℚ), (140141 : ℚ), (649 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  exact ⟨(215938 : ℚ), (140141 : ℚ), (140141 / 215938 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩

theorem rateNetProfit2026 : Feasible ⟨(215938 : ℚ), (116996 : ℚ), (271 / 500 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  exact ⟨(215938 : ℚ), (116996 : ℚ), (58498 / 107969 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩

theorem rateEBITDA2025 : Feasible ⟨(130497 : ℚ), (88652 : ℚ), (679 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  exact ⟨(130497 : ℚ), (88652 : ℚ), (88652 / 130497 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩

theorem rateNetProfit2025 : Feasible ⟨(130497 : ℚ), (74266 : ℚ), (569 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  exact ⟨(130497 : ℚ), (74266 : ℚ), (74266 / 130497 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩

theorem rateEBITDA2024 : Feasible ⟨(60922 : ℚ), (38642 : ℚ), (317 / 500 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  exact ⟨(60922 : ℚ), (38642 : ℚ), (19321 / 30461 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩

theorem rateNetProfit2024 : Feasible ⟨(60922 : ℚ), (32312 : ℚ), (53 / 100 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  exact ⟨(60922 : ℚ), (32312 : ℚ), (16156 / 30461 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩

theorem deliveryBridge (base orders : ℚ) (ho : base < orders) :
    OpenQuestion (fun c => base ≤ c) (fun c => base < fulfill orders c) ∧
    (∀ c, base < fulfill orders c ↔ base < c) :=
  ⟨orders_alone base orders ho, delivery_repair base orders ho⟩

theorem growthBridge :
    (215938 : ℚ) < (392144 : ℚ) ∧ (116996 : ℚ) < (217170 : ℚ) ∧ (116996 : ℚ)/(215938 : ℚ) < (217170 : ℚ)/(392144 : ℚ) := by
  decide +kernel

theorem growthTest :
    (116996 : ℚ)/(215938 : ℚ) < (217170 : ℚ)/(392144 : ℚ) ↔ (392144 : ℚ)/(215938 : ℚ) < (217170 : ℚ)/(116996 : ℚ) := by
  apply margin_growth_iff <;> decide +kernel

theorem valueGap :
    OpenQuestion (fun p : ℚ × ℚ => 0 < p.1 ∧ 0 ≤ p.2)
      (fun p => Clears (21951 / 100 : ℚ) ((20 : ℚ) * p.1) (10 : ℚ) p.2) := by
  exact ⟨⟨((65853 / 5000 : ℚ),0),by decide +kernel,by unfold Clears; decide +kernel⟩,
         ⟨((21951 / 2000 : ℚ),0),by decide +kernel,by unfold Clears; decide +kernel⟩⟩

theorem valueCut (v d : ℚ) :
    Clears (21951 / 100 : ℚ) ((20 : ℚ) * v) (10 : ℚ) d ↔ ((241461 / 1000 : ℚ) - d) / (20 : ℚ) < v := by
  have eq : (21951 / 100 : ℚ) * (1 + (10 : ℚ) / 100) = (241461 / 1000 : ℚ) := by decide +kernel
  rw [← eq]
  exact value_iff _ _ _ _ _ (by decide +kernel)

theorem largeBuyIff (d : ℚ) : Clears (21951 / 100 : ℚ) (250 : ℚ) (10 : ℚ) d ↔ (-8539 / 1000 : ℚ) < d := by
  unfold Clears
  constructor <;> intro a <;> linarith

theorem largeBuy : Forced (fun d => 0 ≤ d) (Clears (21951 / 100 : ℚ) (250 : ℚ) (10 : ℚ)) := by
  apply dividend_floor; decide +kernel

theorem largeBuyMinimal : MinimalBuyPair (21951 / 100 : ℚ) (250 : ℚ) (10 : ℚ) (1 / 200 : ℚ) (1 / 2 : ℚ) := by
  apply robust_pair <;> decide +kernel

theorem smallBuyIff (d : ℚ) : Clears (21951 / 100 : ℚ) (250 : ℚ) (15 : ℚ) d ↔ (4873 / 2000 : ℚ) < d := by
  unfold Clears
  constructor <;> intro a <;> linarith

theorem smallBuy : OpenQuestion (fun d => 0 ≤ d) (Clears (21951 / 100 : ℚ) (250 : ℚ) (15 : ℚ)) := by
  exact ⟨⟨(4873 / 1000 : ℚ),by decide +kernel,by unfold Clears; decide +kernel⟩,⟨0,by decide +kernel,by unfold Clears; decide +kernel⟩⟩

end ReportModels.SourceAudit.May
