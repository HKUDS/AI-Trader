import Init
namespace Bridges
set_option maxRecDepth 6000
set_option maxHeartbeats 3000000
structure State where
  v_px_cover : Rat
  v_px_val : Rat
  v_target_px : Rat
  v_upside : Rat
  v_beta : Rat
  v_rf : Rat
  v_erp : Rat
  v_coe : Rat
  v_dflt_prem : Rat
  v_pretax_cod : Rat
  v_tax : Rat
  v_atcod : Rat
  v_sh_wacc : Rat
  v_st_debt : Rat
  v_lt_debt : Rat
  v_lease_wacc : Rat
  v_mv_debt : Rat
  v_mv_eq : Rat
  v_mv_firm : Rat
  v_we : Rat
  v_wd : Rat
  v_wacc : Rat
  v_cv_g : Rat
  v_cv_g_text : Rat
  v_cv_roic : Rat
  v_gdp_lt : Rat
  v_rev25 : Rat
  v_cn25 : Rat
  v_cn_sh25 : Rat
  v_cogs25 : Rat
  v_rd25 : Rat
  v_sga25 : Rat
  v_gm25 : Rat
  v_cn_g26 : Rat
  v_cn_g27 : Rat
  v_cn_g28 : Rat
  v_cn_g29 : Rat
  v_gr_g26 : Rat
  v_cn26 : Rat
  v_cn27 : Rat
  v_cn28 : Rat
  v_cn29 : Rat
  v_tot26 : Rat
  v_tot27 : Rat
  v_tot28 : Rat
  v_tot29 : Rat
  v_gm26 : Rat
  v_opm26 : Rat
  v_npm26 : Rat
  v_cfo26 : Rat
  v_fcf26 : Rat
  v_pv_op : Rat
  v_excess_cash : Rat
  v_mkt_sec : Rat
  v_debt_dcf : Rat
  v_val_eq : Rat
  v_sh_dcf : Rat
  v_pv_ep : Rat
  v_ic : Rat
  v_pv_op_ep : Rat
  v_eps25 : Rat
  v_eps26 : Rat
  v_eps34 : Rat
  v_cv_g_eps : Rat
  v_pe_cv : Rat
  v_fut_px : Rat
  v_ddm_px : Rat
  v_pe_avg25 : Rat
  v_pe_avg26 : Rat
  v_pe_nvda25 : Rat
  v_rel_val25 : Rat
  v_rel_val26 : Rat
  v_pe_cover : Rat
  v_capex_nvda : Rat
  v_capex_intc : Rat
theorem bridge0 (w : State) (hr1 : (w.v_coe = (w.v_rf + (w.v_beta * w.v_erp)))) :
    ((3043 / 20000 : Rat) ≤ w.v_coe ∧ w.v_coe ≤ (609 / 4000 : Rat)) ↔ ((3043 / 20000 : Rat) ≤ (w.v_rf + (w.v_beta * w.v_erp)) ∧ (w.v_rf + (w.v_beta * w.v_erp)) ≤ (609 / 4000 : Rat)) := by
  rw [hr1]
#print axioms Bridges.bridge0
theorem bridge1 (w : State) (hr2 : (w.v_pretax_cod = (w.v_rf + w.v_dflt_prem))) :
    ((983 / 20000 : Rat) ≤ w.v_pretax_cod ∧ w.v_pretax_cod ≤ (197 / 4000 : Rat)) ↔ ((983 / 20000 : Rat) ≤ (w.v_rf + w.v_dflt_prem) ∧ (w.v_rf + w.v_dflt_prem) ≤ (197 / 4000 : Rat)) := by
  rw [hr2]
#print axioms Bridges.bridge1
theorem bridge2 (w : State) (hr3 : (w.v_atcod = (w.v_pretax_cod * ((1 / 1 : Rat) - w.v_tax)))) (hr2 : (w.v_pretax_cod = (w.v_rf + w.v_dflt_prem))) :
    ((767 / 20000 : Rat) ≤ w.v_atcod ∧ w.v_atcod ≤ (769 / 20000 : Rat)) ↔ ((767 / 20000 : Rat) ≤ ((w.v_rf + w.v_dflt_prem) * ((1 / 1 : Rat) - w.v_tax)) ∧ ((w.v_rf + w.v_dflt_prem) * ((1 / 1 : Rat) - w.v_tax)) ≤ (769 / 20000 : Rat)) := by
  rw [hr3, hr2]
#print axioms Bridges.bridge2
theorem bridge3 (w : State) (hr5 : (w.v_mv_debt = ((w.v_st_debt + w.v_lt_debt) + w.v_lease_wacc))) :
    ((34066500000 / 1 : Rat) ≤ w.v_mv_debt ∧ w.v_mv_debt ≤ (34067500000 / 1 : Rat)) ↔ ((34066500000 / 1 : Rat) ≤ ((w.v_st_debt + w.v_lt_debt) + w.v_lease_wacc) ∧ ((w.v_st_debt + w.v_lt_debt) + w.v_lease_wacc) ≤ (34067500000 / 1 : Rat)) := by
  rw [hr5]
#print axioms Bridges.bridge3
theorem bridge4 (w : State) (hr4 : (w.v_mv_eq = (w.v_sh_wacc * w.v_px_val))) :
    ((4538769500000 / 1 : Rat) ≤ w.v_mv_eq ∧ w.v_mv_eq ≤ (4538770500000 / 1 : Rat)) ↔ ((4538769500000 / 1 : Rat) ≤ (w.v_sh_wacc * w.v_px_val) ∧ (w.v_sh_wacc * w.v_px_val) ≤ (4538770500000 / 1 : Rat)) := by
  rw [hr4]
#print axioms Bridges.bridge4
theorem bridge5 (w : State) (hr6 : (w.v_mv_firm = (w.v_mv_eq + w.v_mv_debt))) (hr4 : (w.v_mv_eq = (w.v_sh_wacc * w.v_px_val))) (hr5 : (w.v_mv_debt = ((w.v_st_debt + w.v_lt_debt) + w.v_lease_wacc))) :
    ((4572836500000 / 1 : Rat) ≤ w.v_mv_firm ∧ w.v_mv_firm ≤ (4572837500000 / 1 : Rat)) ↔ ((4572836500000 / 1 : Rat) ≤ ((w.v_sh_wacc * w.v_px_val) + ((w.v_st_debt + w.v_lt_debt) + w.v_lease_wacc)) ∧ ((w.v_sh_wacc * w.v_px_val) + ((w.v_st_debt + w.v_lt_debt) + w.v_lease_wacc)) ≤ (4572837500000 / 1 : Rat)) := by
  rw [hr6, hr4, hr5]
#print axioms Bridges.bridge5
theorem bridge6 (w : State) (hr7 : (w.v_we = (w.v_mv_eq / w.v_mv_firm))) (_ : w.v_mv_firm ≠ 0) (hr6 : (w.v_mv_firm = (w.v_mv_eq + w.v_mv_debt))) (hr4 : (w.v_mv_eq = (w.v_sh_wacc * w.v_px_val))) (hr5 : (w.v_mv_debt = ((w.v_st_debt + w.v_lt_debt) + w.v_lease_wacc))) :
    ((19851 / 20000 : Rat) ≤ w.v_we ∧ w.v_we ≤ (19853 / 20000 : Rat)) ↔ ((19851 / 20000 : Rat) ≤ ((w.v_sh_wacc * w.v_px_val) / ((w.v_sh_wacc * w.v_px_val) + ((w.v_st_debt + w.v_lt_debt) + w.v_lease_wacc))) ∧ ((w.v_sh_wacc * w.v_px_val) / ((w.v_sh_wacc * w.v_px_val) + ((w.v_st_debt + w.v_lt_debt) + w.v_lease_wacc))) ≤ (19853 / 20000 : Rat)) := by
  rw [hr7, hr6, hr4, hr5]
#print axioms Bridges.bridge6
theorem bridge7 (w : State) (hr8 : (w.v_wd = (w.v_mv_debt / w.v_mv_firm))) (_ : w.v_mv_firm ≠ 0) (hr6 : (w.v_mv_firm = (w.v_mv_eq + w.v_mv_debt))) (hr5 : (w.v_mv_debt = ((w.v_st_debt + w.v_lt_debt) + w.v_lease_wacc))) (hr4 : (w.v_mv_eq = (w.v_sh_wacc * w.v_px_val))) :
    ((147 / 20000 : Rat) ≤ w.v_wd ∧ w.v_wd ≤ (149 / 20000 : Rat)) ↔ ((147 / 20000 : Rat) ≤ (((w.v_st_debt + w.v_lt_debt) + w.v_lease_wacc) / ((w.v_sh_wacc * w.v_px_val) + ((w.v_st_debt + w.v_lt_debt) + w.v_lease_wacc))) ∧ (((w.v_st_debt + w.v_lt_debt) + w.v_lease_wacc) / ((w.v_sh_wacc * w.v_px_val) + ((w.v_st_debt + w.v_lt_debt) + w.v_lease_wacc))) ≤ (149 / 20000 : Rat)) := by
  rw [hr8, hr6, hr5, hr4]
#print axioms Bridges.bridge7
theorem bridge8 (w : State) (hr9 : (w.v_wacc = ((w.v_coe * w.v_we) + (w.v_atcod * w.v_wd)))) (hr1 : (w.v_coe = (w.v_rf + (w.v_beta * w.v_erp)))) (hr7 : (w.v_we = (w.v_mv_eq / w.v_mv_firm))) (_ : w.v_mv_firm ≠ 0) (hr3 : (w.v_atcod = (w.v_pretax_cod * ((1 / 1 : Rat) - w.v_tax)))) (hr8 : (w.v_wd = (w.v_mv_debt / w.v_mv_firm))) (_ : w.v_mv_firm ≠ 0) (hr6 : (w.v_mv_firm = (w.v_mv_eq + w.v_mv_debt))) (hr2 : (w.v_pretax_cod = (w.v_rf + w.v_dflt_prem))) (hr4 : (w.v_mv_eq = (w.v_sh_wacc * w.v_px_val))) (hr5 : (w.v_mv_debt = ((w.v_st_debt + w.v_lt_debt) + w.v_lease_wacc))) :
    ((3027 / 20000 : Rat) ≤ w.v_wacc ∧ w.v_wacc ≤ (3029 / 20000 : Rat)) ↔ ((3027 / 20000 : Rat) ≤ (((w.v_rf + (w.v_beta * w.v_erp)) * ((w.v_sh_wacc * w.v_px_val) / ((w.v_sh_wacc * w.v_px_val) + ((w.v_st_debt + w.v_lt_debt) + w.v_lease_wacc)))) + (((w.v_rf + w.v_dflt_prem) * ((1 / 1 : Rat) - w.v_tax)) * (((w.v_st_debt + w.v_lt_debt) + w.v_lease_wacc) / ((w.v_sh_wacc * w.v_px_val) + ((w.v_st_debt + w.v_lt_debt) + w.v_lease_wacc))))) ∧ (((w.v_rf + (w.v_beta * w.v_erp)) * ((w.v_sh_wacc * w.v_px_val) / ((w.v_sh_wacc * w.v_px_val) + ((w.v_st_debt + w.v_lt_debt) + w.v_lease_wacc)))) + (((w.v_rf + w.v_dflt_prem) * ((1 / 1 : Rat) - w.v_tax)) * (((w.v_st_debt + w.v_lt_debt) + w.v_lease_wacc) / ((w.v_sh_wacc * w.v_px_val) + ((w.v_st_debt + w.v_lt_debt) + w.v_lease_wacc))))) ≤ (3029 / 20000 : Rat)) := by
  rw [hr9, hr1, hr7, hr3, hr8, hr6, hr2, hr4, hr5]
#print axioms Bridges.bridge8
theorem bridge9 (w : State) (hr14 : (w.v_cn26 = (w.v_cn25 * ((1 / 1 : Rat) + w.v_cn_g26)))) :
    ((209146500000 / 1 : Rat) ≤ w.v_cn26 ∧ w.v_cn26 ≤ (209147500000 / 1 : Rat)) ↔ ((209146500000 / 1 : Rat) ≤ (w.v_cn25 * ((1 / 1 : Rat) + w.v_cn_g26)) ∧ (w.v_cn25 * ((1 / 1 : Rat) + w.v_cn_g26)) ≤ (209147500000 / 1 : Rat)) := by
  rw [hr14]
#print axioms Bridges.bridge9
theorem bridge10 (w : State) (hr15 : (w.v_cn27 = (w.v_cn26 * ((1 / 1 : Rat) + w.v_cn_g27)))) (hr14 : (w.v_cn26 = (w.v_cn25 * ((1 / 1 : Rat) + w.v_cn_g26)))) :
    ((334635500000 / 1 : Rat) ≤ w.v_cn27 ∧ w.v_cn27 ≤ (334636500000 / 1 : Rat)) ↔ ((334635500000 / 1 : Rat) ≤ ((w.v_cn25 * ((1 / 1 : Rat) + w.v_cn_g26)) * ((1 / 1 : Rat) + w.v_cn_g27)) ∧ ((w.v_cn25 * ((1 / 1 : Rat) + w.v_cn_g26)) * ((1 / 1 : Rat) + w.v_cn_g27)) ≤ (334636500000 / 1 : Rat)) := by
  rw [hr15, hr14]
#print axioms Bridges.bridge10
theorem bridge11 (w : State) (hr16 : (w.v_cn28 = (w.v_cn27 * ((1 / 1 : Rat) + w.v_cn_g28)))) (hr15 : (w.v_cn27 = (w.v_cn26 * ((1 / 1 : Rat) + w.v_cn_g27)))) (hr14 : (w.v_cn26 = (w.v_cn25 * ((1 / 1 : Rat) + w.v_cn_g26)))) :
    ((532070500000 / 1 : Rat) ≤ w.v_cn28 ∧ w.v_cn28 ≤ (532071500000 / 1 : Rat)) ↔ ((532070500000 / 1 : Rat) ≤ (((w.v_cn25 * ((1 / 1 : Rat) + w.v_cn_g26)) * ((1 / 1 : Rat) + w.v_cn_g27)) * ((1 / 1 : Rat) + w.v_cn_g28)) ∧ (((w.v_cn25 * ((1 / 1 : Rat) + w.v_cn_g26)) * ((1 / 1 : Rat) + w.v_cn_g27)) * ((1 / 1 : Rat) + w.v_cn_g28)) ≤ (532071500000 / 1 : Rat)) := by
  rw [hr16, hr15, hr14]
#print axioms Bridges.bridge11
theorem bridge12 (w : State) (hr17 : (w.v_cn29 = (w.v_cn28 * ((1 / 1 : Rat) + w.v_cn_g29)))) (hr16 : (w.v_cn28 = (w.v_cn27 * ((1 / 1 : Rat) + w.v_cn_g28)))) (hr15 : (w.v_cn27 = (w.v_cn26 * ((1 / 1 : Rat) + w.v_cn_g27)))) (hr14 : (w.v_cn26 = (w.v_cn25 * ((1 / 1 : Rat) + w.v_cn_g26)))) :
    ((819388500000 / 1 : Rat) ≤ w.v_cn29 ∧ w.v_cn29 ≤ (819389500000 / 1 : Rat)) ↔ ((819388500000 / 1 : Rat) ≤ ((((w.v_cn25 * ((1 / 1 : Rat) + w.v_cn_g26)) * ((1 / 1 : Rat) + w.v_cn_g27)) * ((1 / 1 : Rat) + w.v_cn_g28)) * ((1 / 1 : Rat) + w.v_cn_g29)) ∧ ((((w.v_cn25 * ((1 / 1 : Rat) + w.v_cn_g26)) * ((1 / 1 : Rat) + w.v_cn_g27)) * ((1 / 1 : Rat) + w.v_cn_g28)) * ((1 / 1 : Rat) + w.v_cn_g29)) ≤ (819389500000 / 1 : Rat)) := by
  rw [hr17, hr16, hr15, hr14]
#print axioms Bridges.bridge12
theorem bridge13 (w : State) (hr20 : (w.v_pv_op_ep = (w.v_pv_ep + w.v_ic))) :
    ((4205036500000 / 1 : Rat) ≤ w.v_pv_op_ep ∧ w.v_pv_op_ep ≤ (4205037500000 / 1 : Rat)) ↔ ((4205036500000 / 1 : Rat) ≤ (w.v_pv_ep + w.v_ic) ∧ (w.v_pv_ep + w.v_ic) ≤ (4205037500000 / 1 : Rat)) := by
  rw [hr20]
#print axioms Bridges.bridge13
theorem bridge14 (w : State) (hr21 : (w.v_fut_px = (w.v_eps34 * w.v_pe_cv))) :
    ((68797 / 200 : Rat) ≤ w.v_fut_px ∧ w.v_fut_px ≤ (68799 / 200 : Rat)) ↔ ((68797 / 200 : Rat) ≤ (w.v_eps34 * w.v_pe_cv) ∧ (w.v_eps34 * w.v_pe_cv) ≤ (68799 / 200 : Rat)) := by
  rw [hr21]
#print axioms Bridges.bridge14
theorem bridge15 (w : State) (hr24 : (w.v_pe_nvda25 = (w.v_px_val / w.v_eps25))) (_ : w.v_eps25 ≠ 0) :
    ((1247 / 20 : Rat) ≤ w.v_pe_nvda25 ∧ w.v_pe_nvda25 ≤ (1249 / 20 : Rat)) ↔ ((1247 / 20 : Rat) ≤ (w.v_px_val / w.v_eps25) ∧ (w.v_px_val / w.v_eps25) ≤ (1249 / 20 : Rat)) := by
  rw [hr24]
#print axioms Bridges.bridge15
theorem bridge16 (w : State) (hr22 : (w.v_rel_val25 = (w.v_eps25 * w.v_pe_avg25))) :
    ((40123 / 200 : Rat) ≤ w.v_rel_val25 ∧ w.v_rel_val25 ≤ (1605 / 8 : Rat)) ↔ ((40123 / 200 : Rat) ≤ (w.v_eps25 * w.v_pe_avg25) ∧ (w.v_eps25 * w.v_pe_avg25) ≤ (1605 / 8 : Rat)) := by
  rw [hr22]
#print axioms Bridges.bridge16
theorem bridge17 (w : State) (hr23 : (w.v_rel_val26 = (w.v_eps26 * w.v_pe_avg26))) :
    ((25863 / 200 : Rat) ≤ w.v_rel_val26 ∧ w.v_rel_val26 ≤ (5173 / 40 : Rat)) ↔ ((25863 / 200 : Rat) ≤ (w.v_eps26 * w.v_pe_avg26) ∧ (w.v_eps26 * w.v_pe_avg26) ≤ (5173 / 40 : Rat)) := by
  rw [hr23]
#print axioms Bridges.bridge17
end Bridges
