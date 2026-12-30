import Init
namespace Bridges
set_option maxRecDepth 6000
set_option maxHeartbeats 3000000
structure State where
  v_px : Rat
  v_pt : Rat
  v_tgtMult : Rat
  v_fwdPENow : Rat
  v_fwdPESub : Rat
  v_fwdPESp : Rat
  v_pe5yHigh : Rat
  v_pe5yLow : Rat
  v_pe5yMed : Rat
  v_peTTM : Rat
  v_peF1 : Rat
  v_pegF1 : Rat
  v_psTTM : Rat
  v_pcfRatio : Rat
  v_earnYield : Rat
  v_cfps : Rat
  v_debtCapTxt : Rat
  v_debtCapTbl : Rat
  v_indDebtCapTxt : Rat
  v_mktcap : Rat
  v_divYieldP1 : Rat
  v_divYieldTbl : Rat
  v_hi52 : Rat
  v_lo52 : Rat
  v_ret12mTxt : Rat
  v_ret12mTbl : Rat
  v_revFY26 : Rat
  v_revFY25 : Rat
  v_revFY24 : Rat
  v_revFY24bn : Rat
  v_revFY23bn : Rat
  v_revGrowthFY24 : Rat
  v_revQ1FY26 : Rat
  v_revQ2FY26 : Rat
  v_revQ3FY26 : Rat
  v_revQ4FY26 : Rat
  v_revQ1FY25 : Rat
  v_revQ2FY25 : Rat
  v_revQ3FY25 : Rat
  v_revQ4FY25 : Rat
  v_revQ1FY24 : Rat
  v_revQ2FY24 : Rat
  v_revQ3FY24 : Rat
  v_revQ4FY24 : Rat
  v_epsFY26 : Rat
  v_epsFY25 : Rat
  v_epsFY24 : Rat
  v_epsQ1FY26 : Rat
  v_epsQ2FY26 : Rat
  v_epsQ3FY26 : Rat
  v_epsQ4FY26 : Rat
  v_epsQ1FY25 : Rat
  v_epsQ2FY25 : Rat
  v_epsQ3FY25 : Rat
  v_epsQ4FY25 : Rat
  v_epsQ4FY24 : Rat
  v_ttmEPS : Rat
  v_revCAGR : Rat
  v_revQ3FY25bn : Rat
  v_epsYoYQ3 : Rat
  v_graphicsQ3 : Rat
  v_cnQ3 : Rat
  v_gamingQ3 : Rat
  v_provizQ3 : Rat
  v_autoQ3 : Rat
  v_oemQ3 : Rat
  v_graphPctQ3 : Rat
  v_cnPctQ3 : Rat
  v_dcPctQ3 : Rat
  v_gamePctQ3 : Rat
  v_pvPctQ3 : Rat
  v_autoPctQ3 : Rat
  v_oemPctQ3 : Rat
  v_estGraphQ3 : Rat
  v_estDCQ3 : Rat
  v_estGameQ3 : Rat
  v_estPVQ3 : Rat
  v_estAutoQ3 : Rat
  v_estOEMQ3 : Rat
  v_graphMixFY24 : Rat
  v_cnMixFY24 : Rat
  v_gmQ3 : Rat
  v_opexQ3 : Rat
  v_opexPctQ3 : Rat
  v_opIncQ3 : Rat
  v_opMgnQ3 : Rat
  v_opMgnChgYoY : Rat
  v_netMgnQ3 : Rat
  v_netMarginTbl : Rat
  v_gRevQ4 : Rat
  v_gRevTol : Rat
  v_gOpex : Rat
  v_ocfFY24 : Rat
  v_fcfFY24 : Rat
  v_divFY24 : Rat
  v_bbFY24 : Rat
  v_retFY24 : Rat
  v_ocf9m : Rat
  v_div9m : Rat
  v_authNew : Rat
  v_authRem : Rat
  v_ocfQ3 : Rat
  v_ocfQ3YA : Rat
  v_ocfQ3PQ : Rat
  v_divQ3 : Rat
  v_bbQ3 : Rat
  v_cashQ3 : Rat
  v_cashPQ : Rat
  v_ltDebt : Rat
  v_tamAuto : Rat
  v_tamDrive : Rat
  v_tamTrain : Rat
  v_tamValid : Rat
  v_nonUSShare : Rat
  v_salesSurpP1 : Rat
  v_salesSurpTxt : Rat
  v_salesSurpTbl : Rat
  v_projEPSGrowth : Rat
  v_projSalesGrowth : Rat
  v_fwdEPSTgt : Rat
  v_fwdEPSSpot : Rat
  v_upside : Rat
  v_sharesImplied : Rat
  v_ttmRev : Rat
  v_capexQ3 : Rat
  v_capex9m : Rat
  v_capexFY24 : Rat
  v_authPrior : Rat
  v_authUsed : Rat
  v_netIncQ3 : Rat
  v_q4OpIncGuid : Rat
  v_gmPQ : Rat
  v_revFY27base25 : Rat
  v_revFY27base24 : Rat
theorem bridge0 (w : State) (hr1 : (w.v_pt = (w.v_tgtMult * w.v_fwdEPSTgt))) :
    ((31399 / 200 : Rat) ≤ w.v_pt ∧ w.v_pt ≤ (31401 / 200 : Rat)) ↔ ((31399 / 200 : Rat) ≤ (w.v_tgtMult * w.v_fwdEPSTgt) ∧ (w.v_tgtMult * w.v_fwdEPSTgt) ≤ (31401 / 200 : Rat)) := by
  rw [hr1]
#print axioms Bridges.bridge0
theorem bridge1 (w : State) (hr1 : (w.v_pt = (w.v_tgtMult * w.v_fwdEPSTgt))) :
    ((313 / 2 : Rat) ≤ w.v_pt ∧ w.v_pt ≤ (315 / 2 : Rat)) ↔ ((313 / 2 : Rat) ≤ (w.v_tgtMult * w.v_fwdEPSTgt) ∧ (w.v_tgtMult * w.v_fwdEPSTgt) ≤ (315 / 2 : Rat)) := by
  rw [hr1]
#print axioms Bridges.bridge1
theorem bridge2 (w : State) (hr2 : (w.v_fwdPENow = (w.v_px / w.v_fwdEPSSpot))) (_ : w.v_fwdEPSSpot ≠ 0) :
    ((1463 / 40 : Rat) ≤ w.v_fwdPENow ∧ w.v_fwdPENow ≤ (7317 / 200 : Rat)) ↔ ((1463 / 40 : Rat) ≤ (w.v_px / w.v_fwdEPSSpot) ∧ (w.v_px / w.v_fwdEPSSpot) ≤ (7317 / 200 : Rat)) := by
  rw [hr2]
#print axioms Bridges.bridge2
theorem bridge3 (w : State) (hr4 : (w.v_peTTM = (w.v_px / w.v_ttmEPS))) (_ : w.v_ttmEPS ≠ 0) (hr9 : (w.v_ttmEPS = (((w.v_epsQ4FY24 + w.v_epsQ1FY25) + w.v_epsQ2FY25) + w.v_epsQ3FY25))) :
    ((1141 / 20 : Rat) ≤ w.v_peTTM ∧ w.v_peTTM ≤ (1143 / 20 : Rat)) ↔ ((1141 / 20 : Rat) ≤ (w.v_px / (((w.v_epsQ4FY24 + w.v_epsQ1FY25) + w.v_epsQ2FY25) + w.v_epsQ3FY25)) ∧ (w.v_px / (((w.v_epsQ4FY24 + w.v_epsQ1FY25) + w.v_epsQ2FY25) + w.v_epsQ3FY25)) ≤ (1143 / 20 : Rat)) := by
  rw [hr4, hr9]
#print axioms Bridges.bridge3
theorem bridge4 (w : State) (hr3 : (w.v_peF1 = (w.v_px / w.v_epsFY25))) (_ : w.v_epsFY25 ≠ 0) :
    ((1019 / 20 : Rat) ≤ w.v_peF1 ∧ w.v_peF1 ≤ (1021 / 20 : Rat)) ↔ ((1019 / 20 : Rat) ≤ (w.v_px / w.v_epsFY25) ∧ (w.v_px / w.v_epsFY25) ≤ (1021 / 20 : Rat)) := by
  rw [hr3]
#print axioms Bridges.bridge4
theorem bridge5 (w : State) (hr3 : (w.v_peF1 = (w.v_px / w.v_epsFY25))) (_ : w.v_epsFY25 ≠ 0) :
    ((10199 / 200 : Rat) ≤ w.v_peF1 ∧ w.v_peF1 ≤ (10201 / 200 : Rat)) ↔ ((10199 / 200 : Rat) ≤ (w.v_px / w.v_epsFY25) ∧ (w.v_px / w.v_epsFY25) ≤ (10201 / 200 : Rat)) := by
  rw [hr3]
#print axioms Bridges.bridge5
theorem bridge6 (w : State) (hr5 : (w.v_psTTM = (w.v_mktcap / w.v_ttmRev))) (_ : w.v_ttmRev ≠ 0) (hr8 : (w.v_mktcap = (w.v_px * w.v_sharesImplied))) (hr10 : (w.v_ttmRev = (((w.v_revQ4FY24 + w.v_revQ1FY25) + w.v_revQ2FY25) + w.v_revQ3FY25))) :
    ((129 / 4 : Rat) ≤ w.v_psTTM ∧ w.v_psTTM ≤ (647 / 20 : Rat)) ↔ ((129 / 4 : Rat) ≤ ((w.v_px * w.v_sharesImplied) / (((w.v_revQ4FY24 + w.v_revQ1FY25) + w.v_revQ2FY25) + w.v_revQ3FY25)) ∧ ((w.v_px * w.v_sharesImplied) / (((w.v_revQ4FY24 + w.v_revQ1FY25) + w.v_revQ2FY25) + w.v_revQ3FY25)) ≤ (647 / 20 : Rat)) := by
  rw [hr5, hr8, hr10]
#print axioms Bridges.bridge6
theorem bridge7 (w : State) (hr5 : (w.v_psTTM = (w.v_mktcap / w.v_ttmRev))) (_ : w.v_ttmRev ≠ 0) (hr8 : (w.v_mktcap = (w.v_px * w.v_sharesImplied))) (hr10 : (w.v_ttmRev = (((w.v_revQ4FY24 + w.v_revQ1FY25) + w.v_revQ2FY25) + w.v_revQ3FY25))) :
    ((6461 / 200 : Rat) ≤ w.v_psTTM ∧ w.v_psTTM ≤ (6463 / 200 : Rat)) ↔ ((6461 / 200 : Rat) ≤ ((w.v_px * w.v_sharesImplied) / (((w.v_revQ4FY24 + w.v_revQ1FY25) + w.v_revQ2FY25) + w.v_revQ3FY25)) ∧ ((w.v_px * w.v_sharesImplied) / (((w.v_revQ4FY24 + w.v_revQ1FY25) + w.v_revQ2FY25) + w.v_revQ3FY25)) ≤ (6463 / 200 : Rat)) := by
  rw [hr5, hr8, hr10]
#print axioms Bridges.bridge7
theorem bridge8 (w : State) (hr6 : (w.v_pcfRatio = (w.v_px / w.v_cfps))) (_ : w.v_cfps ≠ 0) :
    ((24087 / 200 : Rat) ≤ w.v_pcfRatio ∧ w.v_pcfRatio ≤ (24089 / 200 : Rat)) ↔ ((24087 / 200 : Rat) ≤ (w.v_px / w.v_cfps) ∧ (w.v_px / w.v_cfps) ≤ (24089 / 200 : Rat)) := by
  rw [hr6]
#print axioms Bridges.bridge8
theorem bridge9 (w : State) (hr7 : (w.v_earnYield = ((1 / 1 : Rat) / w.v_peF1))) (_ : w.v_peF1 ≠ 0) (hr3 : (w.v_peF1 = (w.v_px / w.v_epsFY25))) (_ : w.v_epsFY25 ≠ 0) :
    ((393 / 20000 : Rat) ≤ w.v_earnYield ∧ w.v_earnYield ≤ (79 / 4000 : Rat)) ↔ ((393 / 20000 : Rat) ≤ ((1 / 1 : Rat) / (w.v_px / w.v_epsFY25)) ∧ ((1 / 1 : Rat) / (w.v_px / w.v_epsFY25)) ≤ (79 / 4000 : Rat)) := by
  rw [hr7, hr3]
#print axioms Bridges.bridge9
theorem bridge10 (w : State) (hr8 : (w.v_mktcap = (w.v_px * w.v_sharesImplied))) :
    ((3659450000000 / 1 : Rat) ≤ w.v_mktcap ∧ w.v_mktcap ≤ (3659550000000 / 1 : Rat)) ↔ ((3659450000000 / 1 : Rat) ≤ (w.v_px * w.v_sharesImplied) ∧ (w.v_px * w.v_sharesImplied) ≤ (3659550000000 / 1 : Rat)) := by
  rw [hr8]
#print axioms Bridges.bridge10
theorem bridge11 (w : State) (hr8 : (w.v_mktcap = (w.v_px * w.v_sharesImplied))) :
    ((3659535000000 / 1 : Rat) ≤ w.v_mktcap ∧ w.v_mktcap ≤ (3659545000000 / 1 : Rat)) ↔ ((3659535000000 / 1 : Rat) ≤ (w.v_px * w.v_sharesImplied) ∧ (w.v_px * w.v_sharesImplied) ≤ (3659545000000 / 1 : Rat)) := by
  rw [hr8]
#print axioms Bridges.bridge11
theorem bridge12 (w : State) (hr12 : (w.v_revFY26 = (((w.v_revQ1FY26 + w.v_revQ2FY26) + w.v_revQ3FY26) + w.v_revQ4FY26))) :
    ((175825500000 / 1 : Rat) ≤ w.v_revFY26 ∧ w.v_revFY26 ≤ (175826500000 / 1 : Rat)) ↔ ((175825500000 / 1 : Rat) ≤ (((w.v_revQ1FY26 + w.v_revQ2FY26) + w.v_revQ3FY26) + w.v_revQ4FY26) ∧ (((w.v_revQ1FY26 + w.v_revQ2FY26) + w.v_revQ3FY26) + w.v_revQ4FY26) ≤ (175826500000 / 1 : Rat)) := by
  rw [hr12]
#print axioms Bridges.bridge12
theorem bridge13 (w : State) (hr13 : (w.v_revFY24 = (((w.v_revQ1FY24 + w.v_revQ2FY24) + w.v_revQ3FY24) + w.v_revQ4FY24))) :
    ((60921500000 / 1 : Rat) ≤ w.v_revFY24 ∧ w.v_revFY24 ≤ (60922500000 / 1 : Rat)) ↔ ((60921500000 / 1 : Rat) ≤ (((w.v_revQ1FY24 + w.v_revQ2FY24) + w.v_revQ3FY24) + w.v_revQ4FY24) ∧ (((w.v_revQ1FY24 + w.v_revQ2FY24) + w.v_revQ3FY24) + w.v_revQ4FY24) ≤ (60922500000 / 1 : Rat)) := by
  rw [hr13]
#print axioms Bridges.bridge13
theorem bridge14 (w : State) (hr35 : (w.v_revFY24bn = (w.v_revFY23bn * ((1 / 1 : Rat) + w.v_revGrowthFY24)))) :
    ((60915000000 / 1 : Rat) ≤ w.v_revFY24bn ∧ w.v_revFY24bn ≤ (60925000000 / 1 : Rat)) ↔ ((60915000000 / 1 : Rat) ≤ (w.v_revFY23bn * ((1 / 1 : Rat) + w.v_revGrowthFY24)) ∧ (w.v_revFY23bn * ((1 / 1 : Rat) + w.v_revGrowthFY24)) ≤ (60925000000 / 1 : Rat)) := by
  rw [hr35]
#print axioms Bridges.bridge14
theorem bridge15 (w : State) (hr15 : (w.v_epsFY26 = (((w.v_epsQ1FY26 + w.v_epsQ2FY26) + w.v_epsQ3FY26) + w.v_epsQ4FY26))) :
    ((797 / 200 : Rat) ≤ w.v_epsFY26 ∧ w.v_epsFY26 ≤ (799 / 200 : Rat)) ↔ ((797 / 200 : Rat) ≤ (((w.v_epsQ1FY26 + w.v_epsQ2FY26) + w.v_epsQ3FY26) + w.v_epsQ4FY26) ∧ (((w.v_epsQ1FY26 + w.v_epsQ2FY26) + w.v_epsQ3FY26) + w.v_epsQ4FY26) ≤ (799 / 200 : Rat)) := by
  rw [hr15]
#print axioms Bridges.bridge15
theorem bridge16 (w : State) (hr9 : (w.v_ttmEPS = (((w.v_epsQ4FY24 + w.v_epsQ1FY25) + w.v_epsQ2FY25) + w.v_epsQ3FY25))) :
    ((523 / 200 : Rat) ≤ w.v_ttmEPS ∧ w.v_ttmEPS ≤ (21 / 8 : Rat)) ↔ ((523 / 200 : Rat) ≤ (((w.v_epsQ4FY24 + w.v_epsQ1FY25) + w.v_epsQ2FY25) + w.v_epsQ3FY25) ∧ (((w.v_epsQ4FY24 + w.v_epsQ1FY25) + w.v_epsQ2FY25) + w.v_epsQ3FY25) ≤ (21 / 8 : Rat)) := by
  rw [hr9]
#print axioms Bridges.bridge16
theorem bridge17 (w : State) (hr16 : (w.v_revQ3FY25bn = (w.v_graphicsQ3 + w.v_cnQ3))) :
    ((35075000000 / 1 : Rat) ≤ w.v_revQ3FY25bn ∧ w.v_revQ3FY25bn ≤ (35085000000 / 1 : Rat)) ↔ ((35075000000 / 1 : Rat) ≤ (w.v_graphicsQ3 + w.v_cnQ3) ∧ (w.v_graphicsQ3 + w.v_cnQ3) ≤ (35085000000 / 1 : Rat)) := by
  rw [hr16]
#print axioms Bridges.bridge17
theorem bridge18 (w : State) (hr18 : (w.v_opexPctQ3 = (w.v_opexQ3 / w.v_revQ3FY25bn))) (_ : w.v_revQ3FY25bn ≠ 0) (hr16 : (w.v_revQ3FY25bn = (w.v_graphicsQ3 + w.v_cnQ3))) :
    ((173 / 2000 : Rat) ≤ w.v_opexPctQ3 ∧ w.v_opexPctQ3 ≤ (7 / 80 : Rat)) ↔ ((173 / 2000 : Rat) ≤ (w.v_opexQ3 / (w.v_graphicsQ3 + w.v_cnQ3)) ∧ (w.v_opexQ3 / (w.v_graphicsQ3 + w.v_cnQ3)) ≤ (7 / 80 : Rat)) := by
  rw [hr18, hr16]
#print axioms Bridges.bridge18
theorem bridge19 (w : State) (hr20 : (w.v_opIncQ3 = ((w.v_revQ3FY25bn * w.v_gmQ3) - w.v_opexQ3))) (hr16 : (w.v_revQ3FY25bn = (w.v_graphicsQ3 + w.v_cnQ3))) :
    ((23265000000 / 1 : Rat) ≤ w.v_opIncQ3 ∧ w.v_opIncQ3 ≤ (23275000000 / 1 : Rat)) ↔ ((23265000000 / 1 : Rat) ≤ (((w.v_graphicsQ3 + w.v_cnQ3) * w.v_gmQ3) - w.v_opexQ3) ∧ (((w.v_graphicsQ3 + w.v_cnQ3) * w.v_gmQ3) - w.v_opexQ3) ≤ (23275000000 / 1 : Rat)) := by
  rw [hr20, hr16]
#print axioms Bridges.bridge19
theorem bridge20 (w : State) (hr19 : (w.v_opMgnQ3 = (w.v_opIncQ3 / w.v_revQ3FY25bn))) (_ : w.v_revQ3FY25bn ≠ 0) (hr20 : (w.v_opIncQ3 = ((w.v_revQ3FY25bn * w.v_gmQ3) - w.v_opexQ3))) (hr16 : (w.v_revQ3FY25bn = (w.v_graphicsQ3 + w.v_cnQ3))) :
    ((53 / 80 : Rat) ≤ w.v_opMgnQ3 ∧ w.v_opMgnQ3 ≤ (1327 / 2000 : Rat)) ↔ ((53 / 80 : Rat) ≤ ((((w.v_graphicsQ3 + w.v_cnQ3) * w.v_gmQ3) - w.v_opexQ3) / (w.v_graphicsQ3 + w.v_cnQ3)) ∧ ((((w.v_graphicsQ3 + w.v_cnQ3) * w.v_gmQ3) - w.v_opexQ3) / (w.v_graphicsQ3 + w.v_cnQ3)) ≤ (1327 / 2000 : Rat)) := by
  rw [hr19, hr20, hr16]
#print axioms Bridges.bridge20
theorem bridge21 (w : State) (hr21 : (w.v_netMgnQ3 = (w.v_netIncQ3 / w.v_revQ3FY25bn))) (_ : w.v_revQ3FY25bn ≠ 0) (hr16 : (w.v_revQ3FY25bn = (w.v_graphicsQ3 + w.v_cnQ3))) :
    ((113 / 200 : Rat) ≤ w.v_netMgnQ3 ∧ w.v_netMgnQ3 ≤ (23 / 40 : Rat)) ↔ ((113 / 200 : Rat) ≤ (w.v_netIncQ3 / (w.v_graphicsQ3 + w.v_cnQ3)) ∧ (w.v_netIncQ3 / (w.v_graphicsQ3 + w.v_cnQ3)) ≤ (23 / 40 : Rat)) := by
  rw [hr21, hr16]
#print axioms Bridges.bridge21
theorem bridge22 (w : State) (hr26 : (w.v_fcfFY24 = (w.v_ocfFY24 - w.v_capexFY24))) :
    ((11215000000 / 1 : Rat) ≤ w.v_fcfFY24 ∧ w.v_fcfFY24 ≤ (11225000000 / 1 : Rat)) ↔ ((11215000000 / 1 : Rat) ≤ (w.v_ocfFY24 - w.v_capexFY24) ∧ (w.v_ocfFY24 - w.v_capexFY24) ≤ (11225000000 / 1 : Rat)) := by
  rw [hr26]
#print axioms Bridges.bridge22
theorem bridge23 (w : State) (hr27 : (w.v_retFY24 = (w.v_divFY24 + w.v_bbFY24))) :
    ((9925000000 / 1 : Rat) ≤ w.v_retFY24 ∧ w.v_retFY24 ≤ (9935000000 / 1 : Rat)) ↔ ((9925000000 / 1 : Rat) ≤ (w.v_divFY24 + w.v_bbFY24) ∧ (w.v_divFY24 + w.v_bbFY24) ≤ (9935000000 / 1 : Rat)) := by
  rw [hr27]
#print axioms Bridges.bridge23
theorem bridge24 (w : State) (hr38 : (w.v_tamAuto = ((w.v_tamDrive + w.v_tamTrain) + w.v_tamValid))) :
    ((29500000000 / 1 : Rat) ≤ w.v_tamAuto ∧ w.v_tamAuto ≤ (30500000000 / 1 : Rat)) ↔ ((29500000000 / 1 : Rat) ≤ ((w.v_tamDrive + w.v_tamTrain) + w.v_tamValid) ∧ ((w.v_tamDrive + w.v_tamTrain) + w.v_tamValid) ≤ (30500000000 / 1 : Rat)) := by
  rw [hr38]
#print axioms Bridges.bridge24
end Bridges
