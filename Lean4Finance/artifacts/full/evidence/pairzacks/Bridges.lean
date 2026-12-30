import Init
namespace Bridges
set_option maxRecDepth 6000
set_option maxHeartbeats 3000000
structure State where
  v_price : Rat
  v_priceTarget : Rat
  v_fwdPEcur : Rat
  v_targetPE : Rat
  v_peF1 : Rat
  v_peTTM : Rat
  v_psTTM : Rat
  v_mktcap : Rat
  v_epsTTM : Rat
  v_epsFY24A : Rat
  v_epsFY25E : Rat
  v_revFY25E : Rat
  v_revFY26E : Rat
  v_revQ1FY25A : Rat
  v_revQ2FY25A : Rat
  v_revQ4FY24A : Rat
  v_revQ4FY25E : Rat
  v_revQ4G : Rat
  v_revQ3FY24A : Rat
  v_revQ3YoY : Rat
  v_gmQ3 : Rat
  v_opexQ3 : Rat
  v_opIncQ3 : Rat
  v_opMarginQ3 : Rat
  v_dcQ3 : Rat
  v_dcShareQ3 : Rat
  v_cnShareQ3 : Rat
  v_segCNShareFY24 : Rat
  v_cagrRev : Rat
  v_projSalesGrowthF1 : Rat
  v_projEpsGrowthF1 : Rat
  v_cashOct27 : Rat
  v_ltdSept27 : Rat
  v_debtToCap : Rat
  v_authRemaining : Rat
  v_q3Buyback : Rat
  v_ocf9mFY25 : Rat
  v_fcf9mFY25 : Rat
  v_pe5yMed : Rat
  v_subIndFwdPE : Rat
  v_epsFwd12M : Rat
theorem bridge0 (w : State) (hr10 : (w.v_priceTarget = (w.v_targetPE * w.v_epsFwd12M))) :
    ((31399 / 200 : Rat) ≤ w.v_priceTarget ∧ w.v_priceTarget ≤ (31401 / 200 : Rat)) ↔ ((31399 / 200 : Rat) ≤ (w.v_targetPE * w.v_epsFwd12M) ∧ (w.v_targetPE * w.v_epsFwd12M) ≤ (31401 / 200 : Rat)) := by
  rw [hr10]
#print axioms Bridges.bridge0
theorem bridge1 (w : State) (hr9 : (w.v_fwdPEcur = (w.v_price / w.v_epsFwd12M))) (_ : w.v_epsFwd12M ≠ 0) :
    ((1463 / 40 : Rat) ≤ w.v_fwdPEcur ∧ w.v_fwdPEcur ≤ (7317 / 200 : Rat)) ↔ ((1463 / 40 : Rat) ≤ (w.v_price / w.v_epsFwd12M) ∧ (w.v_price / w.v_epsFwd12M) ≤ (7317 / 200 : Rat)) := by
  rw [hr9]
#print axioms Bridges.bridge1
theorem bridge2 (w : State) (hr5 : (w.v_peF1 = (w.v_price / w.v_epsFY25E))) (_ : w.v_epsFY25E ≠ 0) :
    ((1019 / 20 : Rat) ≤ w.v_peF1 ∧ w.v_peF1 ≤ (1021 / 20 : Rat)) ↔ ((1019 / 20 : Rat) ≤ (w.v_price / w.v_epsFY25E) ∧ (w.v_price / w.v_epsFY25E) ≤ (1021 / 20 : Rat)) := by
  rw [hr5]
#print axioms Bridges.bridge2
theorem bridge3 (w : State) (hr5 : (w.v_peF1 = (w.v_price / w.v_epsFY25E))) (_ : w.v_epsFY25E ≠ 0) :
    ((10199 / 200 : Rat) ≤ w.v_peF1 ∧ w.v_peF1 ≤ (10201 / 200 : Rat)) ↔ ((10199 / 200 : Rat) ≤ (w.v_price / w.v_epsFY25E) ∧ (w.v_price / w.v_epsFY25E) ≤ (10201 / 200 : Rat)) := by
  rw [hr5]
#print axioms Bridges.bridge3
theorem bridge4 (w : State) (hr6 : (w.v_peTTM = (w.v_price / w.v_epsTTM))) (_ : w.v_epsTTM ≠ 0) :
    ((1141 / 20 : Rat) ≤ w.v_peTTM ∧ w.v_peTTM ≤ (1143 / 20 : Rat)) ↔ ((1141 / 20 : Rat) ≤ (w.v_price / w.v_epsTTM) ∧ (w.v_price / w.v_epsTTM) ≤ (1143 / 20 : Rat)) := by
  rw [hr6]
#print axioms Bridges.bridge4
theorem bridge5 (w : State) (hr2 : (w.v_projEpsGrowthF1 = ((w.v_epsFY25E / w.v_epsFY24A) - (1 / 1 : Rat)))) (_ : w.v_epsFY24A ≠ 0) :
    ((1003 / 800 : Rat) ≤ w.v_projEpsGrowthF1 ∧ w.v_projEpsGrowthF1 ≤ (25077 / 20000 : Rat)) ↔ ((1003 / 800 : Rat) ≤ ((w.v_epsFY25E / w.v_epsFY24A) - (1 / 1 : Rat)) ∧ ((w.v_epsFY25E / w.v_epsFY24A) - (1 / 1 : Rat)) ≤ (25077 / 20000 : Rat)) := by
  rw [hr2]
#print axioms Bridges.bridge5
end Bridges
