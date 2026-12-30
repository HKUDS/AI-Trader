import Init
namespace Bridges
set_option maxRecDepth 6000
set_option maxHeartbeats 3000000
structure State where
  v_PriceRef : Rat
  v_PT12M : Rat
  v_Upside : Rat
  v_Rev2023A : Rat
  v_Rev2024A : Rat
  v_Rev2025A : Rat
  v_Rev2026E : Rat
  v_GP2026E : Rat
  v_EBIT2026E : Rat
  v_EBIT2023A : Rat
  v_EBIT2025A : Rat
  v_IntInc2026E : Rat
  v_OtherInc2026E : Rat
  v_EBT2026E : Rat
  v_NI2026E : Rat
  v_DilEPS2026E : Rat
  v_PE2026E : Rat
  v_EVEBITDA2026E : Rat
  v_SharesOut : Rat
  v_OpMargin2025A : Rat
  v_GMLowerBound : Rat
  v_EBITMarginFloor : Rat
  v_FCFFloor : Rat
  v_Cash2025A : Rat
  v_Cash2026E : Rat
  v_LTDebt2025A : Rat
  v_NetCashText : Rat
  v_CFO2025A : Rat
  v_CFO2026E : Rat
  v_DA2026E : Rat
  v_NetChgCash2026E : Rat
  v_CashBoP2026E : Rat
  v_RE2025A : Rat
  v_RE2026E : Rat
  v_EBITDA2026E : Rat
  v_Dep2026E : Rat
  v_FCFF2026E : Rat
  v_FCFF2027E : Rat
  v_FCFF2028E : Rat
  v_FCFF2031E : Rat
  v_TV : Rat
  v_DiscFCFF2026E : Rat
  v_DiscFCFF2027E : Rat
  v_DiscFCFF2028E : Rat
  v_DiscFCFF2029E : Rat
  v_DiscFCFF2030E : Rat
  v_DiscFCFF2031E : Rat
  v_DiscTV : Rat
  v_DiscCore : Rat
  v_CashDCF : Rat
  v_EVDCF : Rat
  v_DCFPrice : Rat
  v_WACCTable : Rat
  v_WACCText : Rat
  v_TG : Rat
  v_PEMult : Rat
  v_PEPrice : Rat
  v_WVal : Rat
  v_DCSegRev2025A : Rat
  v_DCShareFY25 : Rat
  v_GrowthFY2025Stated : Rat
  v_GrowthFY2024A : Rat
theorem bridge0 (w : State) (hr12 : (w.v_DilEPS2026E = (w.v_NI2026E / w.v_SharesOut))) (_ : w.v_SharesOut ≠ 0) :
    ((173 / 40 : Rat) ≤ w.v_DilEPS2026E ∧ w.v_DilEPS2026E ≤ (867 / 200 : Rat)) ↔ ((173 / 40 : Rat) ≤ (w.v_NI2026E / w.v_SharesOut) ∧ (w.v_NI2026E / w.v_SharesOut) ≤ (867 / 200 : Rat)) := by
  rw [hr12]
#print axioms Bridges.bridge0
theorem bridge1 (w : State) (hr7 : (w.v_Cash2026E = (w.v_CashBoP2026E + w.v_NetChgCash2026E))) :
    ((140161500000 / 1 : Rat) ≤ w.v_Cash2026E ∧ w.v_Cash2026E ≤ (140162500000 / 1 : Rat)) ↔ ((140161500000 / 1 : Rat) ≤ (w.v_CashBoP2026E + w.v_NetChgCash2026E) ∧ (w.v_CashBoP2026E + w.v_NetChgCash2026E) ≤ (140162500000 / 1 : Rat)) := by
  rw [hr7]
#print axioms Bridges.bridge1
theorem bridge2 (w : State) (hr9 : (w.v_EVDCF = (w.v_DiscCore + w.v_CashDCF))) :
    ((2662551500000 / 1 : Rat) ≤ w.v_EVDCF ∧ w.v_EVDCF ≤ (2662552500000 / 1 : Rat)) ↔ ((2662551500000 / 1 : Rat) ≤ (w.v_DiscCore + w.v_CashDCF) ∧ (w.v_DiscCore + w.v_CashDCF) ≤ (2662552500000 / 1 : Rat)) := by
  rw [hr9]
#print axioms Bridges.bridge2
theorem bridge3 (w : State) (hr10 : (w.v_DCFPrice = (w.v_EVDCF / w.v_SharesOut))) (_ : w.v_SharesOut ≠ 0) (hr9 : (w.v_EVDCF = (w.v_DiscCore + w.v_CashDCF))) :
    ((21467 / 200 : Rat) ≤ w.v_DCFPrice ∧ w.v_DCFPrice ≤ (21469 / 200 : Rat)) ↔ ((21467 / 200 : Rat) ≤ ((w.v_DiscCore + w.v_CashDCF) / w.v_SharesOut) ∧ ((w.v_DiscCore + w.v_CashDCF) / w.v_SharesOut) ≤ (21469 / 200 : Rat)) := by
  rw [hr10, hr9]
#print axioms Bridges.bridge3
theorem bridge4 (w : State) (hr11 : (w.v_PEPrice = (w.v_PEMult * w.v_DilEPS2026E))) (hr12 : (w.v_DilEPS2026E = (w.v_NI2026E / w.v_SharesOut))) (_ : w.v_SharesOut ≠ 0) :
    ((433 / 2 : Rat) ≤ w.v_PEPrice ∧ w.v_PEPrice ≤ (435 / 2 : Rat)) ↔ ((433 / 2 : Rat) ≤ (w.v_PEMult * (w.v_NI2026E / w.v_SharesOut)) ∧ (w.v_PEMult * (w.v_NI2026E / w.v_SharesOut)) ≤ (435 / 2 : Rat)) := by
  rw [hr11, hr12]
#print axioms Bridges.bridge4
end Bridges
