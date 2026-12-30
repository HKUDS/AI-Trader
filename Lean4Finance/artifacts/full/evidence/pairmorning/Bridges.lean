import Init
namespace Bridges
set_option maxRecDepth 6000
set_option maxHeartbeats 3000000
structure State where
  v_price : Rat
  v_fve : Rat
  v_pfve : Rat
  v_mktcapBil : Rat
  v_star5 : Rat
  v_star1 : Rat
  v_discVH : Rat
  v_premVH : Rat
  v_revJanQ : Rat
  v_revJanGuide : Rat
  v_revAprGuide : Rat
  v_gSeqApr : Rat
  v_gRevFY25Table : Rat
  v_gmFY26E : Rat
  v_opmNext3 : Rat
  v_opmFY26E : Rat
  v_revFY26E : Rat
  v_opIncFY26E : Rat
  v_revFY25Table : Rat
  v_revTTM : Rat
  v_epsFY26E : Rat
  v_epsFY27E : Rat
  v_peImpliedFY26 : Rat
  v_peImpliedFY27 : Rat
  v_cashOct24 : Rat
  v_debtOct24 : Rat
  v_wacc : Rat
  v_ebi : Rat
  v_nni : Rat
  v_fcf : Rat
  v_sharesMktCap : Rat
theorem bridge0 (w : State) (hr14 : (w.v_mktcapBil = (w.v_price * w.v_sharesMktCap))) :
    ((3215045000000 / 1 : Rat) ≤ w.v_mktcapBil ∧ w.v_mktcapBil ≤ (3215055000000 / 1 : Rat)) ↔ ((3215045000000 / 1 : Rat) ≤ (w.v_price * w.v_sharesMktCap) ∧ (w.v_price * w.v_sharesMktCap) ≤ (3215055000000 / 1 : Rat)) := by
  rw [hr14]
#print axioms Bridges.bridge0
theorem bridge1 (w : State) (hr8 : (w.v_revAprGuide = (w.v_revJanQ * ((1 / 1 : Rat) + w.v_gSeqApr)))) :
    ((42500000000 / 1 : Rat) ≤ w.v_revAprGuide ∧ w.v_revAprGuide ≤ (43500000000 / 1 : Rat)) ↔ ((42500000000 / 1 : Rat) ≤ (w.v_revJanQ * ((1 / 1 : Rat) + w.v_gSeqApr)) ∧ (w.v_revJanQ * ((1 / 1 : Rat) + w.v_gSeqApr)) ≤ (43500000000 / 1 : Rat)) := by
  rw [hr8]
#print axioms Bridges.bridge1
theorem bridge2 (w : State) (hr12 : (w.v_opIncFY26E = (w.v_revFY26E * w.v_opmFY26E))) :
    ((123679500000 / 1 : Rat) ≤ w.v_opIncFY26E ∧ w.v_opIncFY26E ≤ (123680500000 / 1 : Rat)) ↔ ((123679500000 / 1 : Rat) ≤ (w.v_revFY26E * w.v_opmFY26E) ∧ (w.v_revFY26E * w.v_opmFY26E) ≤ (123680500000 / 1 : Rat)) := by
  rw [hr12]
#print axioms Bridges.bridge2
end Bridges
