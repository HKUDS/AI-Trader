module
public import ResearchCore.SourceAudit

@[expose] public section
set_option autoImplicit false
set_option maxHeartbeats 700000
namespace ReportModels.SourceAudit.November
open ResearchCore.SourceAudit

theorem yoySales2028 : Feasible ⟨(424153 : ℚ), (733933 : ℚ), (173 / 100 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  exact ⟨(424153 : ℚ), (733933 : ℚ), (733933 / 424153 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩

theorem yoyGrossProfit2028 : MinimalConflict ⟨(313347 : ℚ), (530365 : ℚ), (423 / 250 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel

theorem yoyGrossProfit2028Restore : CorrectedFactor ⟨(313347 : ℚ), (530365 : ℚ), (423 / 250 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ ((530365 : ℚ) / (313347 : ℚ)) := by
  apply restore <;> decide +kernel

theorem yoyEBITDA2028 : Feasible ⟨(281840 : ℚ), (478562 : ℚ), (849 / 500 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  exact ⟨(281840 : ℚ), (478562 : ℚ), (239281 / 140920 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩

theorem yoyNetProfit2028 : MinimalConflict ⟨(233714 : ℚ), (397591 : ℚ), (851 / 500 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel

theorem yoyNetProfit2028Restore : CorrectedFactor ⟨(233714 : ℚ), (397591 : ℚ), (851 / 500 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ ((397591 : ℚ) / (233714 : ℚ)) := by
  apply restore <;> decide +kernel

theorem yoyFCF2028 : MinimalConflict ⟨(181115 : ℚ), (342345 : ℚ), (237 / 125 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel

theorem yoyFCF2028Restore : CorrectedFactor ⟨(181115 : ℚ), (342345 : ℚ), (237 / 125 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ ((342345 : ℚ) / (181115 : ℚ)) := by
  apply restore <;> decide +kernel

theorem yoyCAPEX2028 : MinimalConflict ⟨(12285 : ℚ), (15805 : ℚ), (1301 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel

theorem yoyCAPEX2028Restore : CorrectedFactor ⟨(12285 : ℚ), (15805 : ℚ), (1301 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ ((15805 : ℚ) / (12285 : ℚ)) := by
  apply restore <;> decide +kernel

theorem yoySales2027 : Feasible ⟨(215938 : ℚ), (424153 : ℚ), (491 / 250 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  exact ⟨(215938 : ℚ), (424153 : ℚ), (424153 / 215938 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩

theorem yoyGrossProfit2027 : MinimalConflict ⟨(153994 : ℚ), (313347 : ℚ), (507 / 250 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel

theorem yoyGrossProfit2027Restore : CorrectedFactor ⟨(153994 : ℚ), (313347 : ℚ), (507 / 250 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ ((313347 : ℚ) / (153994 : ℚ)) := by
  apply restore <;> decide +kernel

theorem yoyEBITDA2027 : MinimalConflict ⟨(140142 : ℚ), (281840 : ℚ), (101 / 50 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel

theorem yoyEBITDA2027Restore : CorrectedFactor ⟨(140142 : ℚ), (281840 : ℚ), (101 / 50 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ ((281840 : ℚ) / (140142 : ℚ)) := by
  apply restore <;> decide +kernel

theorem yoyNetProfit2027 : MinimalConflict ⟨(116996 : ℚ), (233714 : ℚ), (199 / 100 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel

theorem yoyNetProfit2027Restore : CorrectedFactor ⟨(116996 : ℚ), (233714 : ℚ), (199 / 100 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ ((233714 : ℚ) / (116996 : ℚ)) := by
  apply restore <;> decide +kernel

theorem yoyFCF2027 : MinimalConflict ⟨(96677 : ℚ), (181115 : ℚ), (1883 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel

theorem yoyFCF2027Restore : CorrectedFactor ⟨(96677 : ℚ), (181115 : ℚ), (1883 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ ((181115 : ℚ) / (96677 : ℚ)) := by
  apply restore <;> decide +kernel

theorem yoyCAPEX2027 : MinimalConflict ⟨(6042 : ℚ), (12285 : ℚ), (2037 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel

theorem yoyCAPEX2027Restore : CorrectedFactor ⟨(6042 : ℚ), (12285 : ℚ), (2037 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ ((12285 : ℚ) / (6042 : ℚ)) := by
  apply restore <;> decide +kernel

theorem yoySales2026 : Feasible ⟨(130497 : ℚ), (215938 : ℚ), (331 / 200 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  exact ⟨(130497 : ℚ), (215938 : ℚ), (215938 / 130497 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩

theorem yoyGrossProfit2026 : Feasible ⟨(98505 : ℚ), (153994 : ℚ), (1563 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  exact ⟨(98505 : ℚ), (153994 : ℚ), (153994 / 98505 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩

theorem yoyEBITDA2026 : MinimalConflict ⟨(88652 : ℚ), (140142 : ℚ), (1509 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel

theorem yoyEBITDA2026Restore : CorrectedFactor ⟨(88652 : ℚ), (140142 : ℚ), (1509 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ ((140142 : ℚ) / (88652 : ℚ)) := by
  apply restore <;> decide +kernel

theorem yoyNetProfit2026 : Feasible ⟨(74266 : ℚ), (116996 : ℚ), (63 / 40 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  exact ⟨(74266 : ℚ), (116996 : ℚ), (58498 / 37133 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩

theorem yoyFCF2026 : Feasible ⟨(60855 : ℚ), (96677 : ℚ), (1589 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  exact ⟨(60855 : ℚ), (96677 : ℚ), (96677 / 60855 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩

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

theorem yoyFCF2025 : Feasible ⟨(27023 : ℚ), (60855 : ℚ), (563 / 250 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  exact ⟨(27023 : ℚ), (60855 : ℚ), (60855 / 27023 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩

theorem yoyCAPEX2025 : MinimalConflict ⟨(1069 : ℚ), (3236 : ℚ), (303 / 100 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel

theorem yoyCAPEX2025Restore : CorrectedFactor ⟨(1069 : ℚ), (3236 : ℚ), (303 / 100 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ ((3236 : ℚ) / (1069 : ℚ)) := by
  apply restore <;> decide +kernel

theorem rateEBITDA2028 : MinimalConflict ⟨(733933 : ℚ), (478562 : ℚ), (329 / 500 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel

theorem rateEBITDA2028Restore : CorrectedFactor ⟨(733933 : ℚ), (478562 : ℚ), (329 / 500 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ ((478562 : ℚ) / (733933 : ℚ)) := by
  apply restore <;> decide +kernel

theorem rateNetProfit2028 : MinimalConflict ⟨(733933 : ℚ), (397591 : ℚ), (543 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel

theorem rateNetProfit2028Restore : CorrectedFactor ⟨(733933 : ℚ), (397591 : ℚ), (543 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ ((397591 : ℚ) / (733933 : ℚ)) := by
  apply restore <;> decide +kernel

theorem rateEBITDA2027 : MinimalConflict ⟨(424153 : ℚ), (281840 : ℚ), (133 / 200 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel

theorem rateEBITDA2027Restore : CorrectedFactor ⟨(424153 : ℚ), (281840 : ℚ), (133 / 200 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ ((281840 : ℚ) / (424153 : ℚ)) := by
  apply restore <;> decide +kernel

theorem rateNetProfit2027 : MinimalConflict ⟨(424153 : ℚ), (233714 : ℚ), (11 / 20 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel

theorem rateNetProfit2027Restore : CorrectedFactor ⟨(424153 : ℚ), (233714 : ℚ), (11 / 20 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ ((233714 : ℚ) / (424153 : ℚ)) := by
  apply restore <;> decide +kernel

theorem rateEBITDA2026 : MinimalConflict ⟨(215938 : ℚ), (140142 : ℚ), (619 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel

theorem rateEBITDA2026Restore : CorrectedFactor ⟨(215938 : ℚ), (140142 : ℚ), (619 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ ((140142 : ℚ) / (215938 : ℚ)) := by
  apply restore <;> decide +kernel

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
    (424153 : ℚ) < (733933 : ℚ) ∧ (233714 : ℚ) < (397591 : ℚ) ∧ (233714 : ℚ)/(424153 : ℚ) > (397591 : ℚ)/(733933 : ℚ) := by
  decide +kernel

theorem growthTest :
    (233714 : ℚ)/(424153 : ℚ) < (397591 : ℚ)/(733933 : ℚ) ↔ (733933 : ℚ)/(424153 : ℚ) < (397591 : ℚ)/(233714 : ℚ) := by
  apply margin_growth_iff <;> decide +kernel

theorem valueGap :
    OpenQuestion (fun p : ℚ × ℚ => 0 < p.1 ∧ 0 ≤ p.2)
      (fun p => Clears (12553 / 100 : ℚ) ((13 : ℚ) * p.1) (10 : ℚ) p.2) := by
  exact ⟨⟨((37659 / 3250 : ℚ),0),by decide +kernel,by unfold Clears; decide +kernel⟩,
         ⟨((12553 / 1300 : ℚ),0),by decide +kernel,by unfold Clears; decide +kernel⟩⟩

theorem valueCut (v d : ℚ) :
    Clears (12553 / 100 : ℚ) ((13 : ℚ) * v) (10 : ℚ) d ↔ ((138083 / 1000 : ℚ) - d) / (13 : ℚ) < v := by
  have eq : (12553 / 100 : ℚ) * (1 + (10 : ℚ) / 100) = (138083 / 1000 : ℚ) := by decide +kernel
  rw [← eq]
  exact value_iff _ _ _ _ _ (by decide +kernel)

theorem largeBuyIff (d : ℚ) : Clears (12553 / 100 : ℚ) (200 : ℚ) (10 : ℚ) d ↔ (-61917 / 1000 : ℚ) < d := by
  unfold Clears
  constructor <;> intro a <;> linarith

theorem largeBuy : Forced (fun d => 0 ≤ d) (Clears (12553 / 100 : ℚ) (200 : ℚ) (10 : ℚ)) := by
  apply dividend_floor; decide +kernel

theorem largeBuyMinimal : MinimalBuyPair (12553 / 100 : ℚ) (200 : ℚ) (10 : ℚ) (1 / 200 : ℚ) (1 / 2 : ℚ) := by
  apply robust_pair <;> decide +kernel

theorem smallBuyIff (d : ℚ) : Clears (12553 / 100 : ℚ) (200 : ℚ) (15 : ℚ) d ↔ (-111281 / 2000 : ℚ) < d := by
  unfold Clears
  constructor <;> intro a <;> linarith

theorem smallBuy : Forced (fun d => 0 ≤ d) (Clears (12553 / 100 : ℚ) (200 : ℚ) (15 : ℚ)) := by
  apply dividend_floor; decide +kernel

theorem smallBuyMinimal : MinimalBuyPair (12553 / 100 : ℚ) (200 : ℚ) (15 : ℚ) (1 / 200 : ℚ) (1 / 2 : ℚ) := by
  apply robust_pair <;> decide +kernel

end ReportModels.SourceAudit.November
