import Init
namespace Bridges
set_option maxRecDepth 6000
set_option maxHeartbeats 3000000
structure State where
  v_px_ref : Rat
  v_px_alt : Rat
  v_eps_prem_fy26f : Rat
  v_eps_prem_fy27f : Rat
  v_rev_prem_fy26f : Rat
  v_rev_prem_fy27f : Rat
  v_divyield_fy26f : Rat
  v_rule95_fy25 : Rat
  v_rule95_fy26f : Rat
  v_rule95_fy27f : Rat
  v_target_peg_fy26f : Rat
  v_target_peg_fy27f : Rat
  v_iv_fy26f : Rat
  v_iv_fy27f : Rat
  v_iv_exit : Rat
  v_ret_hdr : Rat
  v_ret_exec : Rat
  v_ret_p57 : Rat
  v_cash_st_fy24 : Rat
  v_cash_st_fy25 : Rat
  v_ap_fy26f : Rat
  v_st_debt_fy24 : Rat
  v_st_debt_fy26f : Rat
  v_lease_cur_fy26f : Rat
  v_other_cl_fy26f : Rat
  v_total_cl_fy26f : Rat
  v_lt_debt_fy24 : Rat
  v_lt_debt_fy26f : Rat
  v_lease_nc_fy24 : Rat
  v_lease_nc_fy25 : Rat
  v_lease_nc_fy26f : Rat
  v_total_ltl_fy24 : Rat
  v_total_ltl_fy25 : Rat
  v_total_ltl_fy26f : Rat
  v_total_liab_fy26f : Rat
  v_total_assets_fy26f : Rat
  v_equity_fy24 : Rat
  v_equity_fy25 : Rat
  v_equity_fy26f : Rat
  v_equity_fy27f : Rat
  v_total_debt_fy24 : Rat
  v_total_debt_fy25 : Rat
  v_total_debt_fy26f : Rat
  v_bvps_fy26f : Rat
  v_roae_fy25 : Rat
  v_roae_fy26f : Rat
  v_roae_fy27f : Rat
  v_cfo_fy26f : Rat
  v_beg_cash_fy26f : Rat
  v_end_cash_fy26f : Rat
  v_tam_A_2026f : Rat
  v_tam_D_2026f : Rat
  v_tam_F_2026f : Rat
  v_tam_avg_2026f : Rat
  v_prot_rev : Rat
  v_royalty_rate : Rat
  v_royalty_annual : Rat
  v_pv_base : Rat
  v_prem10 : Rat
  v_prem_npv_10 : Rat
  v_patent_pct : Rat
  v_q1rev : Rat
  v_q1rev_fig : Rat
  v_q1rev_py : Rat
  v_q1yoy_fig : Rat
  v_q1yoy_text : Rat
  v_geo_us : Rat
  v_geo_sg : Rat
  v_geo_tw : Rat
  v_geo_cn : Rat
  v_geo_oth : Rat
  v_seg_dc : Rat
  v_seg_gaming : Rat
  v_seg_proviz : Rat
  v_seg_auto : Rat
  v_ipo_px : Rat
  v_tsr_x : Rat
  v_px_2024 : Rat
  v_tsr_2020_24 : Rat
theorem bridge0 (w : State) (hr22 : (w.v_total_cl_fy26f = (((w.v_ap_fy26f + w.v_st_debt_fy26f) + w.v_lease_cur_fy26f) + w.v_other_cl_fy26f))) :
    ((21004500000 / 1 : Rat) ≤ w.v_total_cl_fy26f ∧ w.v_total_cl_fy26f ≤ (21005500000 / 1 : Rat)) ↔ ((21004500000 / 1 : Rat) ≤ (((w.v_ap_fy26f + w.v_st_debt_fy26f) + w.v_lease_cur_fy26f) + w.v_other_cl_fy26f) ∧ (((w.v_ap_fy26f + w.v_st_debt_fy26f) + w.v_lease_cur_fy26f) + w.v_other_cl_fy26f) ≤ (21005500000 / 1 : Rat)) := by
  rw [hr22]
#print axioms Bridges.bridge0
theorem bridge1 (w : State) (hr23 : (w.v_total_liab_fy26f = (w.v_total_cl_fy26f + w.v_total_ltl_fy26f))) (hr22 : (w.v_total_cl_fy26f = (((w.v_ap_fy26f + w.v_st_debt_fy26f) + w.v_lease_cur_fy26f) + w.v_other_cl_fy26f))) :
    ((31160500000 / 1 : Rat) ≤ w.v_total_liab_fy26f ∧ w.v_total_liab_fy26f ≤ (31161500000 / 1 : Rat)) ↔ ((31160500000 / 1 : Rat) ≤ ((((w.v_ap_fy26f + w.v_st_debt_fy26f) + w.v_lease_cur_fy26f) + w.v_other_cl_fy26f) + w.v_total_ltl_fy26f) ∧ ((((w.v_ap_fy26f + w.v_st_debt_fy26f) + w.v_lease_cur_fy26f) + w.v_other_cl_fy26f) + w.v_total_ltl_fy26f) ≤ (31161500000 / 1 : Rat)) := by
  rw [hr23, hr22]
#print axioms Bridges.bridge1
theorem bridge2 (w : State) (hr24 : (w.v_total_assets_fy26f = (w.v_total_liab_fy26f + w.v_equity_fy26f))) (hr23 : (w.v_total_liab_fy26f = (w.v_total_cl_fy26f + w.v_total_ltl_fy26f))) (hr22 : (w.v_total_cl_fy26f = (((w.v_ap_fy26f + w.v_st_debt_fy26f) + w.v_lease_cur_fy26f) + w.v_other_cl_fy26f))) :
    ((223591500000 / 1 : Rat) ≤ w.v_total_assets_fy26f ∧ w.v_total_assets_fy26f ≤ (223592500000 / 1 : Rat)) ↔ ((223591500000 / 1 : Rat) ≤ (((((w.v_ap_fy26f + w.v_st_debt_fy26f) + w.v_lease_cur_fy26f) + w.v_other_cl_fy26f) + w.v_total_ltl_fy26f) + w.v_equity_fy26f) ∧ (((((w.v_ap_fy26f + w.v_st_debt_fy26f) + w.v_lease_cur_fy26f) + w.v_other_cl_fy26f) + w.v_total_ltl_fy26f) + w.v_equity_fy26f) ≤ (223592500000 / 1 : Rat)) := by
  rw [hr24, hr23, hr22]
#print axioms Bridges.bridge2
theorem bridge3 (w : State) (hr25 : (w.v_total_debt_fy26f = (w.v_st_debt_fy26f + w.v_lt_debt_fy26f))) :
    ((9981500000 / 1 : Rat) ≤ w.v_total_debt_fy26f ∧ w.v_total_debt_fy26f ≤ (9982500000 / 1 : Rat)) ↔ ((9981500000 / 1 : Rat) ≤ (w.v_st_debt_fy26f + w.v_lt_debt_fy26f) ∧ (w.v_st_debt_fy26f + w.v_lt_debt_fy26f) ≤ (9982500000 / 1 : Rat)) := by
  rw [hr25]
#print axioms Bridges.bridge3
theorem bridge4 (w : State) (hr32 : (w.v_tam_avg_2026f = (((w.v_tam_A_2026f + w.v_tam_D_2026f) + w.v_tam_F_2026f) / (((1 / 1 : Rat) + (1 / 1 : Rat)) + (1 / 1 : Rat))))) (_ : (((1 / 1 : Rat) + (1 / 1 : Rat)) + (1 / 1 : Rat)) ≠ 0) :
    ((706500000000 / 1 : Rat) ≤ w.v_tam_avg_2026f ∧ w.v_tam_avg_2026f ≤ (707500000000 / 1 : Rat)) ↔ ((706500000000 / 1 : Rat) ≤ (((w.v_tam_A_2026f + w.v_tam_D_2026f) + w.v_tam_F_2026f) / (((1 / 1 : Rat) + (1 / 1 : Rat)) + (1 / 1 : Rat))) ∧ (((w.v_tam_A_2026f + w.v_tam_D_2026f) + w.v_tam_F_2026f) / (((1 / 1 : Rat) + (1 / 1 : Rat)) + (1 / 1 : Rat))) ≤ (707500000000 / 1 : Rat)) := by
  rw [hr32]
#print axioms Bridges.bridge4
theorem bridge5 (w : State) (hr38 : (w.v_royalty_annual = (w.v_prot_rev * w.v_royalty_rate))) :
    ((6625000000 / 1 : Rat) ≤ w.v_royalty_annual ∧ w.v_royalty_annual ≤ (6635000000 / 1 : Rat)) ↔ ((6625000000 / 1 : Rat) ≤ (w.v_prot_rev * w.v_royalty_rate) ∧ (w.v_prot_rev * w.v_royalty_rate) ≤ (6635000000 / 1 : Rat)) := by
  rw [hr38]
#print axioms Bridges.bridge5
theorem bridge6 (w : State) (hr39 : (w.v_prem_npv_10 = (w.v_pv_base * w.v_prem10))) :
    ((4050000000 / 1 : Rat) ≤ w.v_prem_npv_10 ∧ w.v_prem_npv_10 ≤ (4150000000 / 1 : Rat)) ↔ ((4050000000 / 1 : Rat) ≤ (w.v_pv_base * w.v_prem10) ∧ (w.v_pv_base * w.v_prem10) ≤ (4150000000 / 1 : Rat)) := by
  rw [hr39]
#print axioms Bridges.bridge6
end Bridges
