import Init
namespace Bridges
set_option maxRecDepth 6000
set_option maxHeartbeats 3000000
structure State where
  v_rev_ttm : Rat
  v_rev_last : Rat
  v_years_gap : Rat
  v_g_recent : Rat
  v_ind_g_us : Rat
  v_ebit_in : Rat
  v_int_exp : Rat
  v_bv_equity : Rat
  v_bv_debt : Rat
  v_cash : Rat
  v_nonop : Rat
  v_minority : Rat
  v_shares : Rat
  v_price : Rat
  v_tax_eff : Rat
  v_tax_marg : Rat
  v_tax_y10 : Rat
  v_g_next : Rat
  v_g_2to5 : Rat
  v_om_next : Rat
  v_om_target : Rat
  v_conv_year : Rat
  v_s2c_1to5 : Rat
  v_s2c_6to10 : Rat
  v_s2c_base : Rat
  v_rf : Rat
  v_wacc_init : Rat
  v_wacc_y10 : Rat
  v_wacc_term : Rat
  v_roic_term : Rat
  v_g_term : Rat
  v_rest_g_y10 : Rat
  v_ai_mkt_now : Rat
  v_ai_mkt_y5 : Rat
  v_ai_mkt_y10 : Rat
  v_ai_share_now : Rat
  v_ai_share_y5 : Rat
  v_ai_share_y10 : Rat
  v_ai_om_now : Rat
  v_ai_om_y10 : Rat
  v_auto_mkt_now : Rat
  v_auto_mkt_y5 : Rat
  v_auto_mkt_y10 : Rat
  v_auto_share_now : Rat
  v_auto_share_y5 : Rat
  v_auto_share_y10 : Rat
  v_auto_om_now : Rat
  v_auto_om_y10 : Rat
  v_rest_rev_base : Rat
  v_rest_rev_y1 : Rat
  v_rest_rev_y3 : Rat
  v_rest_rev_y4 : Rat
  v_rest_rev_y10 : Rat
  v_ai_rev_base : Rat
  v_ai_rev_y1 : Rat
  v_ai_rev_y3 : Rat
  v_ai_rev_y4 : Rat
  v_ai_rev_y10 : Rat
  v_auto_rev_base : Rat
  v_auto_rev_y1 : Rat
  v_auto_rev_y3 : Rat
  v_auto_rev_y4 : Rat
  v_auto_rev_y10 : Rat
  v_rev_y1_total : Rat
  v_rev_y10_total : Rat
  v_rest_om_base : Rat
  v_rest_om_y1 : Rat
  v_rest_om_y2 : Rat
  v_rest_ebit_base : Rat
  v_rest_ebit_y1 : Rat
  v_rest_ebit_term : Rat
  v_ai_ebit_base : Rat
  v_ai_ebit_y1 : Rat
  v_ai_ebit_term : Rat
  v_auto_ebit_base : Rat
  v_auto_ebit_y1 : Rat
  v_auto_ebit_term : Rat
  v_op_ebit_adj : Rat
  v_rest_ebit1t_base : Rat
  v_rest_ebit1t_y1 : Rat
  v_rest_ebit1t_term : Rat
  v_ai_ebit1t_base : Rat
  v_ai_ebit1t_y1 : Rat
  v_ai_ebit1t_term : Rat
  v_auto_ebit1t_base : Rat
  v_auto_ebit1t_y1 : Rat
  v_auto_ebit1t_term : Rat
  v_rest_reinv_y1 : Rat
  v_ai_reinv_y1 : Rat
  v_auto_reinv_y1 : Rat
  v_rest_reinv_term : Rat
  v_ai_reinv_term : Rat
  v_auto_reinv_term : Rat
  v_reinv_rate_term : Rat
  v_fcff_rest_y1 : Rat
  v_fcff_ai_y1 : Rat
  v_fcff_auto_y1 : Rat
  v_fcff_rest_term : Rat
  v_fcff_ai_term : Rat
  v_fcff_auto_term : Rat
  v_tv_rest : Rat
  v_tv_ai : Rat
  v_tv_auto : Rat
  v_disc_y1 : Rat
  v_disc_y10 : Rat
  v_val_rest : Rat
  v_val_ai : Rat
  v_val_auto : Rat
  v_val_op : Rat
  v_debt_val : Rat
  v_val_equity : Rat
  v_vps : Rat
  v_price_to_value : Rat
  v_overval_pct : Rat
  v_invest_cap_base : Rat
  v_rd_asset : Rat
  v_rd_adj : Rat
  v_roic_base : Rat
  v_roic_rest_label : Rat
  v_roic_y10 : Rat
  v_roic_marginal : Rat
  v_ebit_merged_y1 : Rat
  v_coc_q1_semi : Rat
  v_coc_med_semi : Rat
  v_coc_q3_semi : Rat
  v_coc_ind_global : Rat
  v_pv_ebit10 : Rat
  v_pv_fcff10 : Rat
  v_reinv_value_effect : Rat
  v_coe : Rat
  v_cod_after_tax : Rat
  v_erp_weighted : Rat
  v_beta_levered : Rat
  v_equity_mv : Rat
  v_debt_mv : Rat
theorem bridge0 (w : State) (hr37 : (w.v_tax_y10 = w.v_tax_marg)) :
    ((49 / 20000 : Rat) ≤ w.v_tax_y10 ∧ w.v_tax_y10 ≤ (51 / 20000 : Rat)) ↔ ((49 / 20000 : Rat) ≤ w.v_tax_marg ∧ w.v_tax_marg ≤ (51 / 20000 : Rat)) := by
  rw [hr37]
#print axioms Bridges.bridge0
theorem bridge1 (w : State) (hr38 : (w.v_wacc_y10 = w.v_wacc_term)) :
    ((16979999999999997 / 20000000000000000000 : Rat) ≤ w.v_wacc_y10 ∧ w.v_wacc_y10 ≤ (16979999999999999 / 20000000000000000000 : Rat)) ↔ ((16979999999999997 / 20000000000000000000 : Rat) ≤ w.v_wacc_term ∧ w.v_wacc_term ≤ (16979999999999999 / 20000000000000000000 : Rat)) := by
  rw [hr38]
#print axioms Bridges.bridge1
theorem bridge2 (w : State) (hr36 : (w.v_g_term = w.v_rf)) :
    ((149 / 400000 : Rat) ≤ w.v_g_term ∧ w.v_g_term ≤ (747 / 2000000 : Rat)) ↔ ((149 / 400000 : Rat) ≤ w.v_rf ∧ w.v_rf ≤ (747 / 2000000 : Rat)) := by
  rw [hr36]
#print axioms Bridges.bridge2
theorem bridge3 (w : State) (hr39 : (w.v_rest_g_y10 = w.v_g_term)) (hr36 : (w.v_g_term = w.v_rf)) :
    ((149 / 400000 : Rat) ≤ w.v_rest_g_y10 ∧ w.v_rest_g_y10 ≤ (747 / 2000000 : Rat)) ↔ ((149 / 400000 : Rat) ≤ w.v_rf ∧ w.v_rf ≤ (747 / 2000000 : Rat)) := by
  rw [hr39, hr36]
#print axioms Bridges.bridge3
theorem bridge4 (w : State) (hr1 : (w.v_rest_rev_base = ((w.v_rev_ttm - w.v_ai_rev_base) - w.v_auto_rev_base))) (hr4 : (w.v_ai_rev_base = (w.v_ai_mkt_now * w.v_ai_share_now))) (hr5 : (w.v_auto_rev_base = (w.v_auto_mkt_now * w.v_auto_share_now))) :
    ((31106500000 / 1 : Rat) ≤ w.v_rest_rev_base ∧ w.v_rest_rev_base ≤ (31107500000 / 1 : Rat)) ↔ ((31106500000 / 1 : Rat) ≤ ((w.v_rev_ttm - (w.v_ai_mkt_now * w.v_ai_share_now)) - (w.v_auto_mkt_now * w.v_auto_share_now)) ∧ ((w.v_rev_ttm - (w.v_ai_mkt_now * w.v_ai_share_now)) - (w.v_auto_mkt_now * w.v_auto_share_now)) ≤ (31107500000 / 1 : Rat)) := by
  rw [hr1, hr4, hr5]
#print axioms Bridges.bridge4
theorem bridge5 (w : State) (hr13 : (w.v_rest_rev_y1 = (w.v_rest_rev_base * ((1 / 1 : Rat) + w.v_g_next)))) (hr1 : (w.v_rest_rev_base = ((w.v_rev_ttm - w.v_ai_rev_base) - w.v_auto_rev_base))) (hr4 : (w.v_ai_rev_base = (w.v_ai_mkt_now * w.v_ai_share_now))) (hr5 : (w.v_auto_rev_base = (w.v_auto_mkt_now * w.v_auto_share_now))) :
    ((71546099999999991 / 2000000 : Rat) ≤ w.v_rest_rev_y1 ∧ w.v_rest_rev_y1 ≤ (71546099999999993 / 2000000 : Rat)) ↔ ((71546099999999991 / 2000000 : Rat) ≤ (((w.v_rev_ttm - (w.v_ai_mkt_now * w.v_ai_share_now)) - (w.v_auto_mkt_now * w.v_auto_share_now)) * ((1 / 1 : Rat) + w.v_g_next)) ∧ (((w.v_rev_ttm - (w.v_ai_mkt_now * w.v_ai_share_now)) - (w.v_auto_mkt_now * w.v_auto_share_now)) * ((1 / 1 : Rat) + w.v_g_next)) ≤ (71546099999999993 / 2000000 : Rat)) := by
  rw [hr13, hr1, hr4, hr5]
#print axioms Bridges.bridge5
theorem bridge6 (w : State) (hr4 : (w.v_ai_rev_base = (w.v_ai_mkt_now * w.v_ai_share_now))) :
    ((63999500000 / 1 : Rat) ≤ w.v_ai_rev_base ∧ w.v_ai_rev_base ≤ (64000500000 / 1 : Rat)) ↔ ((63999500000 / 1 : Rat) ≤ (w.v_ai_mkt_now * w.v_ai_share_now) ∧ (w.v_ai_mkt_now * w.v_ai_share_now) ≤ (64000500000 / 1 : Rat)) := by
  rw [hr4]
#print axioms Bridges.bridge6
theorem bridge7 (w : State) (hr6 : (w.v_ai_rev_y10 = (w.v_ai_mkt_y10 * w.v_ai_share_y10))) :
    ((299999500000 / 1 : Rat) ≤ w.v_ai_rev_y10 ∧ w.v_ai_rev_y10 ≤ (300000500000 / 1 : Rat)) ↔ ((299999500000 / 1 : Rat) ≤ (w.v_ai_mkt_y10 * w.v_ai_share_y10) ∧ (w.v_ai_mkt_y10 * w.v_ai_share_y10) ≤ (300000500000 / 1 : Rat)) := by
  rw [hr6]
#print axioms Bridges.bridge7
theorem bridge8 (w : State) (hr5 : (w.v_auto_rev_base = (w.v_auto_mkt_now * w.v_auto_share_now))) :
    ((1199500000 / 1 : Rat) ≤ w.v_auto_rev_base ∧ w.v_auto_rev_base ≤ (1200500000 / 1 : Rat)) ↔ ((1199500000 / 1 : Rat) ≤ (w.v_auto_mkt_now * w.v_auto_share_now) ∧ (w.v_auto_mkt_now * w.v_auto_share_now) ≤ (1200500000 / 1 : Rat)) := by
  rw [hr5]
#print axioms Bridges.bridge8
theorem bridge9 (w : State) (hr7 : (w.v_auto_rev_y10 = (w.v_auto_mkt_y10 * w.v_auto_share_y10))) :
    ((29999500000 / 1 : Rat) ≤ w.v_auto_rev_y10 ∧ w.v_auto_rev_y10 ≤ (30000500000 / 1 : Rat)) ↔ ((29999500000 / 1 : Rat) ≤ (w.v_auto_mkt_y10 * w.v_auto_share_y10) ∧ (w.v_auto_mkt_y10 * w.v_auto_share_y10) ≤ (30000500000 / 1 : Rat)) := by
  rw [hr7]
#print axioms Bridges.bridge9
theorem bridge10 (w : State) (hr2 : (w.v_rest_om_base = (w.v_rest_ebit_base / w.v_rest_rev_base))) (_ : w.v_rest_rev_base ≠ 0) (hr3 : (w.v_rest_ebit_base = (((w.v_ebit_in + w.v_rd_adj) - w.v_ai_ebit_base) - w.v_auto_ebit_base))) (hr1 : (w.v_rest_rev_base = ((w.v_rev_ttm - w.v_ai_rev_base) - w.v_auto_rev_base))) (hr8 : (w.v_ai_ebit_base = (w.v_ai_rev_base * w.v_ai_om_now))) (hr9 : (w.v_auto_ebit_base = (w.v_auto_rev_base * w.v_auto_om_now))) (hr4 : (w.v_ai_rev_base = (w.v_ai_mkt_now * w.v_ai_share_now))) (hr5 : (w.v_auto_rev_base = (w.v_auto_mkt_now * w.v_auto_share_now))) :
    ((14250168772302053 / 2000000000000000000 : Rat) ≤ w.v_rest_om_base ∧ w.v_rest_om_base ≤ (2850033754460411 / 400000000000000000 : Rat)) ↔ ((14250168772302053 / 2000000000000000000 : Rat) ≤ ((((w.v_ebit_in + w.v_rd_adj) - ((w.v_ai_mkt_now * w.v_ai_share_now) * w.v_ai_om_now)) - ((w.v_auto_mkt_now * w.v_auto_share_now) * w.v_auto_om_now)) / ((w.v_rev_ttm - (w.v_ai_mkt_now * w.v_ai_share_now)) - (w.v_auto_mkt_now * w.v_auto_share_now))) ∧ ((((w.v_ebit_in + w.v_rd_adj) - ((w.v_ai_mkt_now * w.v_ai_share_now) * w.v_ai_om_now)) - ((w.v_auto_mkt_now * w.v_auto_share_now) * w.v_auto_om_now)) / ((w.v_rev_ttm - (w.v_ai_mkt_now * w.v_ai_share_now)) - (w.v_auto_mkt_now * w.v_auto_share_now))) ≤ (2850033754460411 / 400000000000000000 : Rat)) := by
  rw [hr2, hr3, hr1, hr8, hr9, hr4, hr5]
#print axioms Bridges.bridge10
theorem bridge11 (w : State) (hr3 : (w.v_rest_ebit_base = (((w.v_ebit_in + w.v_rd_adj) - w.v_ai_ebit_base) - w.v_auto_ebit_base))) (hr8 : (w.v_ai_ebit_base = (w.v_ai_rev_base * w.v_ai_om_now))) (hr9 : (w.v_auto_ebit_base = (w.v_auto_rev_base * w.v_auto_om_now))) (hr4 : (w.v_ai_rev_base = (w.v_ai_mkt_now * w.v_ai_share_now))) (hr5 : (w.v_auto_rev_base = (w.v_auto_mkt_now * w.v_auto_share_now))) :
    ((22163500000 / 1 : Rat) ≤ w.v_rest_ebit_base ∧ w.v_rest_ebit_base ≤ (22164500000 / 1 : Rat)) ↔ ((22163500000 / 1 : Rat) ≤ (((w.v_ebit_in + w.v_rd_adj) - ((w.v_ai_mkt_now * w.v_ai_share_now) * w.v_ai_om_now)) - ((w.v_auto_mkt_now * w.v_auto_share_now) * w.v_auto_om_now)) ∧ (((w.v_ebit_in + w.v_rd_adj) - ((w.v_ai_mkt_now * w.v_ai_share_now) * w.v_ai_om_now)) - ((w.v_auto_mkt_now * w.v_auto_share_now) * w.v_auto_om_now)) ≤ (22164500000 / 1 : Rat)) := by
  rw [hr3, hr8, hr9, hr4, hr5]
#print axioms Bridges.bridge11
theorem bridge12 (w : State) (hr14 : (w.v_rest_ebit_y1 = (w.v_rest_om_y1 * w.v_rest_rev_y1))) (hr13 : (w.v_rest_rev_y1 = (w.v_rest_rev_base * ((1 / 1 : Rat) + w.v_g_next)))) (hr1 : (w.v_rest_rev_base = ((w.v_rev_ttm - w.v_ai_rev_base) - w.v_auto_rev_base))) (hr4 : (w.v_ai_rev_base = (w.v_ai_mkt_now * w.v_ai_share_now))) (hr5 : (w.v_auto_rev_base = (w.v_auto_mkt_now * w.v_auto_share_now))) :
    ((23252482450 / 1 : Rat) ≤ w.v_rest_ebit_y1 ∧ w.v_rest_ebit_y1 ≤ (23252482550 / 1 : Rat)) ↔ ((23252482450 / 1 : Rat) ≤ (w.v_rest_om_y1 * (((w.v_rev_ttm - (w.v_ai_mkt_now * w.v_ai_share_now)) - (w.v_auto_mkt_now * w.v_auto_share_now)) * ((1 / 1 : Rat) + w.v_g_next))) ∧ (w.v_rest_om_y1 * (((w.v_rev_ttm - (w.v_ai_mkt_now * w.v_ai_share_now)) - (w.v_auto_mkt_now * w.v_auto_share_now)) * ((1 / 1 : Rat) + w.v_g_next))) ≤ (23252482550 / 1 : Rat)) := by
  rw [hr14, hr13, hr1, hr4, hr5]
#print axioms Bridges.bridge12
theorem bridge13 (w : State) (hr8 : (w.v_ai_ebit_base = (w.v_ai_rev_base * w.v_ai_om_now))) (hr4 : (w.v_ai_rev_base = (w.v_ai_mkt_now * w.v_ai_share_now))) :
    ((41599500000 / 1 : Rat) ≤ w.v_ai_ebit_base ∧ w.v_ai_ebit_base ≤ (41600500000 / 1 : Rat)) ↔ ((41599500000 / 1 : Rat) ≤ ((w.v_ai_mkt_now * w.v_ai_share_now) * w.v_ai_om_now) ∧ ((w.v_ai_mkt_now * w.v_ai_share_now) * w.v_ai_om_now) ≤ (41600500000 / 1 : Rat)) := by
  rw [hr8, hr4]
#print axioms Bridges.bridge13
theorem bridge14 (w : State) (hr9 : (w.v_auto_ebit_base = (w.v_auto_rev_base * w.v_auto_om_now))) (hr5 : (w.v_auto_rev_base = (w.v_auto_mkt_now * w.v_auto_share_now))) :
    ((779500000 / 1 : Rat) ≤ w.v_auto_ebit_base ∧ w.v_auto_ebit_base ≤ (780500000 / 1 : Rat)) ↔ ((779500000 / 1 : Rat) ≤ ((w.v_auto_mkt_now * w.v_auto_share_now) * w.v_auto_om_now) ∧ ((w.v_auto_mkt_now * w.v_auto_share_now) * w.v_auto_om_now) ≤ (780500000 / 1 : Rat)) := by
  rw [hr9, hr5]
#print axioms Bridges.bridge14
theorem bridge15 (w : State) (hr10 : (w.v_rest_ebit1t_base = (w.v_rest_ebit_base * ((1 / 1 : Rat) - w.v_tax_eff)))) (hr3 : (w.v_rest_ebit_base = (((w.v_ebit_in + w.v_rd_adj) - w.v_ai_ebit_base) - w.v_auto_ebit_base))) (hr8 : (w.v_ai_ebit_base = (w.v_ai_rev_base * w.v_ai_om_now))) (hr9 : (w.v_auto_ebit_base = (w.v_auto_rev_base * w.v_auto_om_now))) (hr4 : (w.v_ai_rev_base = (w.v_ai_mkt_now * w.v_ai_share_now))) (hr5 : (w.v_auto_rev_base = (w.v_auto_mkt_now * w.v_auto_share_now))) :
    ((19216187500 / 1 : Rat) ≤ w.v_rest_ebit1t_base ∧ w.v_rest_ebit1t_base ≤ (19216188500 / 1 : Rat)) ↔ ((19216187500 / 1 : Rat) ≤ ((((w.v_ebit_in + w.v_rd_adj) - ((w.v_ai_mkt_now * w.v_ai_share_now) * w.v_ai_om_now)) - ((w.v_auto_mkt_now * w.v_auto_share_now) * w.v_auto_om_now)) * ((1 / 1 : Rat) - w.v_tax_eff)) ∧ ((((w.v_ebit_in + w.v_rd_adj) - ((w.v_ai_mkt_now * w.v_ai_share_now) * w.v_ai_om_now)) - ((w.v_auto_mkt_now * w.v_auto_share_now) * w.v_auto_om_now)) * ((1 / 1 : Rat) - w.v_tax_eff)) ≤ (19216188500 / 1 : Rat)) := by
  rw [hr10, hr3, hr8, hr9, hr4, hr5]
#print axioms Bridges.bridge15
theorem bridge16 (w : State) (hr17 : (w.v_rest_ebit1t_y1 = (w.v_rest_ebit_y1 * ((1 / 1 : Rat) - w.v_tax_eff)))) (hr14 : (w.v_rest_ebit_y1 = (w.v_rest_om_y1 * w.v_rest_rev_y1))) (hr13 : (w.v_rest_rev_y1 = (w.v_rest_rev_base * ((1 / 1 : Rat) + w.v_g_next)))) (hr1 : (w.v_rest_rev_base = ((w.v_rev_ttm - w.v_ai_rev_base) - w.v_auto_rev_base))) (hr4 : (w.v_ai_rev_base = (w.v_ai_mkt_now * w.v_ai_share_now))) (hr5 : (w.v_auto_rev_base = (w.v_auto_mkt_now * w.v_auto_share_now))) :
    ((403198046549 / 20 : Rat) ≤ w.v_rest_ebit1t_y1 ∧ w.v_rest_ebit1t_y1 ≤ (403198046551 / 20 : Rat)) ↔ ((403198046549 / 20 : Rat) ≤ ((w.v_rest_om_y1 * (((w.v_rev_ttm - (w.v_ai_mkt_now * w.v_ai_share_now)) - (w.v_auto_mkt_now * w.v_auto_share_now)) * ((1 / 1 : Rat) + w.v_g_next))) * ((1 / 1 : Rat) - w.v_tax_eff)) ∧ ((w.v_rest_om_y1 * (((w.v_rev_ttm - (w.v_ai_mkt_now * w.v_ai_share_now)) - (w.v_auto_mkt_now * w.v_auto_share_now)) * ((1 / 1 : Rat) + w.v_g_next))) * ((1 / 1 : Rat) - w.v_tax_eff)) ≤ (403198046551 / 20 : Rat)) := by
  rw [hr17, hr14, hr13, hr1, hr4, hr5]
#print axioms Bridges.bridge16
theorem bridge17 (w : State) (hr26 : (w.v_rest_ebit1t_term = (w.v_rest_ebit_term * ((1 / 1 : Rat) - w.v_tax_y10)))) (hr37 : (w.v_tax_y10 = w.v_tax_marg)) :
    ((8658659055993629 / 200000 : Rat) ≤ w.v_rest_ebit1t_term ∧ w.v_rest_ebit1t_term ≤ (8658659055993631 / 200000 : Rat)) ↔ ((8658659055993629 / 200000 : Rat) ≤ (w.v_rest_ebit_term * ((1 / 1 : Rat) - w.v_tax_marg)) ∧ (w.v_rest_ebit_term * ((1 / 1 : Rat) - w.v_tax_marg)) ≤ (8658659055993631 / 200000 : Rat)) := by
  rw [hr26, hr37]
#print axioms Bridges.bridge17
theorem bridge18 (w : State) (hr11 : (w.v_ai_ebit1t_base = (w.v_ai_ebit_base * ((1 / 1 : Rat) - w.v_tax_eff)))) (hr8 : (w.v_ai_ebit_base = (w.v_ai_rev_base * w.v_ai_om_now))) (hr4 : (w.v_ai_rev_base = (w.v_ai_mkt_now * w.v_ai_share_now))) :
    ((36067150000 / 1 : Rat) ≤ w.v_ai_ebit1t_base ∧ w.v_ai_ebit1t_base ≤ (36067250000 / 1 : Rat)) ↔ ((36067150000 / 1 : Rat) ≤ (((w.v_ai_mkt_now * w.v_ai_share_now) * w.v_ai_om_now) * ((1 / 1 : Rat) - w.v_tax_eff)) ∧ (((w.v_ai_mkt_now * w.v_ai_share_now) * w.v_ai_om_now) * ((1 / 1 : Rat) - w.v_tax_eff)) ≤ (36067250000 / 1 : Rat)) := by
  rw [hr11, hr8, hr4]
#print axioms Bridges.bridge18
theorem bridge19 (w : State) (hr18 : (w.v_ai_ebit1t_y1 = (w.v_ai_ebit_y1 * ((1 / 1 : Rat) - w.v_tax_eff)))) :
    ((114639595200000009 / 2000000 : Rat) ≤ w.v_ai_ebit1t_y1 ∧ w.v_ai_ebit1t_y1 ≤ (114639595200000011 / 2000000 : Rat)) ↔ ((114639595200000009 / 2000000 : Rat) ≤ (w.v_ai_ebit_y1 * ((1 / 1 : Rat) - w.v_tax_eff)) ∧ (w.v_ai_ebit_y1 * ((1 / 1 : Rat) - w.v_tax_eff)) ≤ (114639595200000011 / 2000000 : Rat)) := by
  rw [hr18]
#print axioms Bridges.bridge19
theorem bridge20 (w : State) (hr12 : (w.v_auto_ebit1t_base = (w.v_auto_ebit_base * ((1 / 1 : Rat) - w.v_tax_eff)))) (hr9 : (w.v_auto_ebit_base = (w.v_auto_rev_base * w.v_auto_om_now))) (hr5 : (w.v_auto_rev_base = (w.v_auto_mkt_now * w.v_auto_share_now))) :
    ((676255000 / 1 : Rat) ≤ w.v_auto_ebit1t_base ∧ w.v_auto_ebit1t_base ≤ (676265000 / 1 : Rat)) ↔ ((676255000 / 1 : Rat) ≤ (((w.v_auto_mkt_now * w.v_auto_share_now) * w.v_auto_om_now) * ((1 / 1 : Rat) - w.v_tax_eff)) ∧ (((w.v_auto_mkt_now * w.v_auto_share_now) * w.v_auto_om_now) * ((1 / 1 : Rat) - w.v_tax_eff)) ≤ (676265000 / 1 : Rat)) := by
  rw [hr12, hr9, hr5]
#print axioms Bridges.bridge20
theorem bridge21 (w : State) (hr19 : (w.v_auto_ebit1t_y1 = (w.v_auto_ebit_y1 * ((1 / 1 : Rat) - w.v_tax_eff)))) :
    ((1710937750 / 1 : Rat) ≤ w.v_auto_ebit1t_y1 ∧ w.v_auto_ebit1t_y1 ≤ (1710937850 / 1 : Rat)) ↔ ((1710937750 / 1 : Rat) ≤ (w.v_auto_ebit_y1 * ((1 / 1 : Rat) - w.v_tax_eff)) ∧ (w.v_auto_ebit_y1 * ((1 / 1 : Rat) - w.v_tax_eff)) ≤ (1710937850 / 1 : Rat)) := by
  rw [hr19]
#print axioms Bridges.bridge21
theorem bridge22 (w : State) (hr20 : (w.v_rest_reinv_y1 = ((w.v_rest_rev_y4 - w.v_rest_rev_y3) / w.v_s2c_1to5))) (_ : w.v_s2c_1to5 ≠ 0) :
    ((11354366069999989 / 4000000 : Rat) ≤ w.v_rest_reinv_y1 ∧ w.v_rest_reinv_y1 ≤ (56771830349999947 / 20000000 : Rat)) ↔ ((11354366069999989 / 4000000 : Rat) ≤ ((w.v_rest_rev_y4 - w.v_rest_rev_y3) / w.v_s2c_1to5) ∧ ((w.v_rest_rev_y4 - w.v_rest_rev_y3) / w.v_s2c_1to5) ≤ (56771830349999947 / 20000000 : Rat)) := by
  rw [hr20]
#print axioms Bridges.bridge22
theorem bridge23 (w : State) (hr21 : (w.v_ai_reinv_y1 = ((w.v_ai_rev_y4 - w.v_ai_rev_y3) / w.v_s2c_1to5))) (_ : w.v_s2c_1to5 ≠ 0) :
    ((12665550000 / 1 : Rat) ≤ w.v_ai_reinv_y1 ∧ w.v_ai_reinv_y1 ≤ (12665650000 / 1 : Rat)) ↔ ((12665550000 / 1 : Rat) ≤ ((w.v_ai_rev_y4 - w.v_ai_rev_y3) / w.v_s2c_1to5) ∧ ((w.v_ai_rev_y4 - w.v_ai_rev_y3) / w.v_s2c_1to5) ≤ (12665650000 / 1 : Rat)) := by
  rw [hr21]
#print axioms Bridges.bridge23
theorem bridge24 (w : State) (hr22 : (w.v_auto_reinv_y1 = ((w.v_auto_rev_y4 - w.v_auto_rev_y3) / w.v_s2c_1to5))) (_ : w.v_s2c_1to5 ≠ 0) :
    ((5011199999999997 / 4000000 : Rat) ≤ w.v_auto_reinv_y1 ∧ w.v_auto_reinv_y1 ≤ (25055999999999987 / 20000000 : Rat)) ↔ ((5011199999999997 / 4000000 : Rat) ≤ ((w.v_auto_rev_y4 - w.v_auto_rev_y3) / w.v_s2c_1to5) ∧ ((w.v_auto_rev_y4 - w.v_auto_rev_y3) / w.v_s2c_1to5) ≤ (25055999999999987 / 20000000 : Rat)) := by
  rw [hr22]
#print axioms Bridges.bridge24
theorem bridge25 (w : State) (hr27 : (w.v_rest_reinv_term = ((w.v_g_term / w.v_roic_term) * w.v_rest_ebit1t_term))) (_ : w.v_roic_term ≠ 0) (hr36 : (w.v_g_term = w.v_rf)) (hr26 : (w.v_rest_ebit1t_term = (w.v_rest_ebit_term * ((1 / 1 : Rat) - w.v_tax_y10)))) (hr37 : (w.v_tax_y10 = w.v_tax_marg)) :
    ((1614839913942811 / 200000 : Rat) ≤ w.v_rest_reinv_term ∧ w.v_rest_reinv_term ≤ (1614839913942813 / 200000 : Rat)) ↔ ((1614839913942811 / 200000 : Rat) ≤ ((w.v_rf / w.v_roic_term) * (w.v_rest_ebit_term * ((1 / 1 : Rat) - w.v_tax_marg))) ∧ ((w.v_rf / w.v_roic_term) * (w.v_rest_ebit_term * ((1 / 1 : Rat) - w.v_tax_marg))) ≤ (1614839913942813 / 200000 : Rat)) := by
  rw [hr27, hr36, hr26, hr37]
#print axioms Bridges.bridge25
theorem bridge26 (w : State) (hr28 : (w.v_ai_reinv_term = ((w.v_g_term / w.v_roic_term) * w.v_ai_ebit1t_term))) (_ : w.v_roic_term ≠ 0) (hr36 : (w.v_g_term = w.v_rf)) :
    ((26116620745 / 1 : Rat) ≤ w.v_ai_reinv_term ∧ w.v_ai_reinv_term ≤ (26116620755 / 1 : Rat)) ↔ ((26116620745 / 1 : Rat) ≤ ((w.v_rf / w.v_roic_term) * w.v_ai_ebit1t_term) ∧ ((w.v_rf / w.v_roic_term) * w.v_ai_ebit1t_term) ≤ (26116620755 / 1 : Rat)) := by
  rw [hr28, hr36]
#print axioms Bridges.bridge26
theorem bridge27 (w : State) (hr29 : (w.v_auto_reinv_term = ((w.v_g_term / w.v_roic_term) * w.v_auto_ebit1t_term))) (_ : w.v_roic_term ≠ 0) (hr36 : (w.v_g_term = w.v_rf)) :
    ((5223324149 / 2 : Rat) ≤ w.v_auto_reinv_term ∧ w.v_auto_reinv_term ≤ (5223324151 / 2 : Rat)) ↔ ((5223324149 / 2 : Rat) ≤ ((w.v_rf / w.v_roic_term) * w.v_auto_ebit1t_term) ∧ ((w.v_rf / w.v_roic_term) * w.v_auto_ebit1t_term) ≤ (5223324151 / 2 : Rat)) := by
  rw [hr29, hr36]
#print axioms Bridges.bridge27
theorem bridge28 (w : State) (hr23 : (w.v_fcff_rest_y1 = (w.v_rest_ebit1t_y1 - w.v_rest_reinv_y1))) (hr17 : (w.v_rest_ebit1t_y1 = (w.v_rest_ebit_y1 * ((1 / 1 : Rat) - w.v_tax_eff)))) (hr20 : (w.v_rest_reinv_y1 = ((w.v_rest_rev_y4 - w.v_rest_rev_y3) / w.v_s2c_1to5))) (_ : w.v_s2c_1to5 ≠ 0) (hr14 : (w.v_rest_ebit_y1 = (w.v_rest_om_y1 * w.v_rest_rev_y1))) (hr13 : (w.v_rest_rev_y1 = (w.v_rest_rev_base * ((1 / 1 : Rat) + w.v_g_next)))) (hr1 : (w.v_rest_rev_base = ((w.v_rev_ttm - w.v_ai_rev_base) - w.v_auto_rev_base))) (hr4 : (w.v_ai_rev_base = (w.v_ai_mkt_now * w.v_ai_share_now))) (hr5 : (w.v_auto_rev_base = (w.v_auto_mkt_now * w.v_auto_share_now))) :
    ((6928524324000001 / 400000 : Rat) ≤ w.v_fcff_rest_y1 ∧ w.v_fcff_rest_y1 ≤ (34642621620000007 / 2000000 : Rat)) ↔ ((6928524324000001 / 400000 : Rat) ≤ (((w.v_rest_om_y1 * (((w.v_rev_ttm - (w.v_ai_mkt_now * w.v_ai_share_now)) - (w.v_auto_mkt_now * w.v_auto_share_now)) * ((1 / 1 : Rat) + w.v_g_next))) * ((1 / 1 : Rat) - w.v_tax_eff)) - ((w.v_rest_rev_y4 - w.v_rest_rev_y3) / w.v_s2c_1to5)) ∧ (((w.v_rest_om_y1 * (((w.v_rev_ttm - (w.v_ai_mkt_now * w.v_ai_share_now)) - (w.v_auto_mkt_now * w.v_auto_share_now)) * ((1 / 1 : Rat) + w.v_g_next))) * ((1 / 1 : Rat) - w.v_tax_eff)) - ((w.v_rest_rev_y4 - w.v_rest_rev_y3) / w.v_s2c_1to5)) ≤ (34642621620000007 / 2000000 : Rat)) := by
  rw [hr23, hr17, hr20, hr14, hr13, hr1, hr4, hr5]
#print axioms Bridges.bridge28
theorem bridge29 (w : State) (hr24 : (w.v_fcff_ai_y1 = (w.v_ai_ebit1t_y1 - w.v_ai_reinv_y1))) (hr18 : (w.v_ai_ebit1t_y1 = (w.v_ai_ebit_y1 * ((1 / 1 : Rat) - w.v_tax_eff)))) (hr21 : (w.v_ai_reinv_y1 = ((w.v_ai_rev_y4 - w.v_ai_rev_y3) / w.v_s2c_1to5))) (_ : w.v_s2c_1to5 ≠ 0) :
    ((8930839520000001 / 200000 : Rat) ≤ w.v_fcff_ai_y1 ∧ w.v_fcff_ai_y1 ≤ (8930839520000003 / 200000 : Rat)) ↔ ((8930839520000001 / 200000 : Rat) ≤ ((w.v_ai_ebit_y1 * ((1 / 1 : Rat) - w.v_tax_eff)) - ((w.v_ai_rev_y4 - w.v_ai_rev_y3) / w.v_s2c_1to5)) ∧ ((w.v_ai_ebit_y1 * ((1 / 1 : Rat) - w.v_tax_eff)) - ((w.v_ai_rev_y4 - w.v_ai_rev_y3) / w.v_s2c_1to5)) ≤ (8930839520000003 / 200000 : Rat)) := by
  rw [hr24, hr18, hr21]
#print axioms Bridges.bridge29
theorem bridge30 (w : State) (hr25 : (w.v_fcff_auto_y1 = (w.v_auto_ebit1t_y1 - w.v_auto_reinv_y1))) (hr19 : (w.v_auto_ebit1t_y1 = (w.v_auto_ebit_y1 * ((1 / 1 : Rat) - w.v_tax_eff)))) (hr22 : (w.v_auto_reinv_y1 = ((w.v_auto_rev_y4 - w.v_auto_rev_y3) / w.v_s2c_1to5))) (_ : w.v_s2c_1to5 ≠ 0) :
    ((91627560000000129 / 200000000 : Rat) ≤ w.v_fcff_auto_y1 ∧ w.v_fcff_auto_y1 ≤ (91627560000000131 / 200000000 : Rat)) ↔ ((91627560000000129 / 200000000 : Rat) ≤ ((w.v_auto_ebit_y1 * ((1 / 1 : Rat) - w.v_tax_eff)) - ((w.v_auto_rev_y4 - w.v_auto_rev_y3) / w.v_s2c_1to5)) ∧ ((w.v_auto_ebit_y1 * ((1 / 1 : Rat) - w.v_tax_eff)) - ((w.v_auto_rev_y4 - w.v_auto_rev_y3) / w.v_s2c_1to5)) ≤ (91627560000000131 / 200000000 : Rat)) := by
  rw [hr25, hr19, hr22]
#print axioms Bridges.bridge30
theorem bridge31 (w : State) (hr30 : (w.v_fcff_rest_term = (w.v_rest_ebit1t_term - w.v_rest_reinv_term))) (hr27 : (w.v_rest_reinv_term = ((w.v_g_term / w.v_roic_term) * w.v_rest_ebit1t_term))) (_ : w.v_roic_term ≠ 0) (hr26 : (w.v_rest_ebit1t_term = (w.v_rest_ebit_term * ((1 / 1 : Rat) - w.v_tax_y10)))) (hr36 : (w.v_g_term = w.v_rf)) (hr37 : (w.v_tax_y10 = w.v_tax_marg)) :
    ((7043819142050817 / 200000 : Rat) ≤ w.v_fcff_rest_term ∧ w.v_fcff_rest_term ≤ (7043819142050819 / 200000 : Rat)) ↔ ((7043819142050817 / 200000 : Rat) ≤ ((w.v_rest_ebit_term * ((1 / 1 : Rat) - w.v_tax_marg)) - ((w.v_rf / w.v_roic_term) * (w.v_rest_ebit_term * ((1 / 1 : Rat) - w.v_tax_marg)))) ∧ ((w.v_rest_ebit_term * ((1 / 1 : Rat) - w.v_tax_marg)) - ((w.v_rf / w.v_roic_term) * (w.v_rest_ebit_term * ((1 / 1 : Rat) - w.v_tax_marg)))) ≤ (7043819142050819 / 200000 : Rat)) := by
  rw [hr30, hr27, hr26, hr36, hr37]
#print axioms Bridges.bridge31
theorem bridge32 (w : State) (hr31 : (w.v_fcff_ai_term = (w.v_ai_ebit1t_term - w.v_ai_reinv_term))) (hr28 : (w.v_ai_reinv_term = ((w.v_g_term / w.v_roic_term) * w.v_ai_ebit1t_term))) (_ : w.v_roic_term ≠ 0) (hr36 : (w.v_g_term = w.v_rf)) :
    ((113918879245 / 1 : Rat) ≤ w.v_fcff_ai_term ∧ w.v_fcff_ai_term ≤ (113918879255 / 1 : Rat)) ↔ ((113918879245 / 1 : Rat) ≤ (w.v_ai_ebit1t_term - ((w.v_rf / w.v_roic_term) * w.v_ai_ebit1t_term)) ∧ (w.v_ai_ebit1t_term - ((w.v_rf / w.v_roic_term) * w.v_ai_ebit1t_term)) ≤ (113918879255 / 1 : Rat)) := by
  rw [hr31, hr28, hr36]
#print axioms Bridges.bridge32
theorem bridge33 (w : State) (hr32 : (w.v_fcff_auto_term = (w.v_auto_ebit1t_term - w.v_auto_reinv_term))) (hr29 : (w.v_auto_reinv_term = ((w.v_g_term / w.v_roic_term) * w.v_auto_ebit1t_term))) (_ : w.v_roic_term ≠ 0) (hr36 : (w.v_g_term = w.v_rf)) :
    ((22783775849 / 2 : Rat) ≤ w.v_fcff_auto_term ∧ w.v_fcff_auto_term ≤ (22783775851 / 2 : Rat)) ↔ ((22783775849 / 2 : Rat) ≤ (w.v_auto_ebit1t_term - ((w.v_rf / w.v_roic_term) * w.v_auto_ebit1t_term)) ∧ (w.v_auto_ebit1t_term - ((w.v_rf / w.v_roic_term) * w.v_auto_ebit1t_term)) ≤ (22783775851 / 2 : Rat)) := by
  rw [hr32, hr29, hr36]
#print axioms Bridges.bridge33
theorem bridge34 (w : State) (hr33 : (w.v_tv_rest = (w.v_fcff_rest_term / (w.v_wacc_term - w.v_g_term)))) (_ : (w.v_wacc_term - w.v_g_term) ≠ 0) (hr30 : (w.v_fcff_rest_term = (w.v_rest_ebit1t_term - w.v_rest_reinv_term))) (hr27 : (w.v_rest_reinv_term = ((w.v_g_term / w.v_roic_term) * w.v_rest_ebit1t_term))) (_ : w.v_roic_term ≠ 0) (hr26 : (w.v_rest_ebit1t_term = (w.v_rest_ebit_term * ((1 / 1 : Rat) - w.v_tax_y10)))) (hr36 : (w.v_g_term = w.v_rf)) (hr37 : (w.v_tax_y10 = w.v_tax_marg)) :
    ((1479793937405633 / 2000 : Rat) ≤ w.v_tv_rest ∧ w.v_tv_rest ≤ (295958787481127 / 400 : Rat)) ↔ ((1479793937405633 / 2000 : Rat) ≤ (((w.v_rest_ebit_term * ((1 / 1 : Rat) - w.v_tax_marg)) - ((w.v_rf / w.v_roic_term) * (w.v_rest_ebit_term * ((1 / 1 : Rat) - w.v_tax_marg)))) / (w.v_wacc_term - w.v_rf)) ∧ (((w.v_rest_ebit_term * ((1 / 1 : Rat) - w.v_tax_marg)) - ((w.v_rf / w.v_roic_term) * (w.v_rest_ebit_term * ((1 / 1 : Rat) - w.v_tax_marg)))) / (w.v_wacc_term - w.v_rf)) ≤ (295958787481127 / 400 : Rat)) := by
  rw [hr33, hr30, hr27, hr26, hr36, hr37]
#print axioms Bridges.bridge34
theorem bridge35 (w : State) (hr34 : (w.v_tv_ai = (w.v_fcff_ai_term / (w.v_wacc_term - w.v_g_term)))) (_ : (w.v_wacc_term - w.v_g_term) ≠ 0) (hr31 : (w.v_fcff_ai_term = (w.v_ai_ebit1t_term - w.v_ai_reinv_term))) (hr28 : (w.v_ai_reinv_term = ((w.v_g_term / w.v_roic_term) * w.v_ai_ebit1t_term))) (_ : w.v_roic_term ≠ 0) (hr36 : (w.v_g_term = w.v_rf)) :
    ((47865075315126049 / 20000 : Rat) ≤ w.v_tv_ai ∧ w.v_tv_ai ≤ (47865075315126051 / 20000 : Rat)) ↔ ((47865075315126049 / 20000 : Rat) ≤ ((w.v_ai_ebit1t_term - ((w.v_rf / w.v_roic_term) * w.v_ai_ebit1t_term)) / (w.v_wacc_term - w.v_rf)) ∧ ((w.v_ai_ebit1t_term - ((w.v_rf / w.v_roic_term) * w.v_ai_ebit1t_term)) / (w.v_wacc_term - w.v_rf)) ≤ (47865075315126051 / 20000 : Rat)) := by
  rw [hr34, hr31, hr28, hr36]
#print axioms Bridges.bridge35
theorem bridge36 (w : State) (hr35 : (w.v_tv_auto = (w.v_fcff_auto_term / (w.v_wacc_term - w.v_g_term)))) (_ : (w.v_wacc_term - w.v_g_term) ≠ 0) (hr32 : (w.v_fcff_auto_term = (w.v_auto_ebit1t_term - w.v_auto_reinv_term))) (hr29 : (w.v_auto_reinv_term = ((w.v_g_term / w.v_roic_term) * w.v_auto_ebit1t_term))) (_ : w.v_roic_term ≠ 0) (hr36 : (w.v_g_term = w.v_rf)) :
    ((47865075315126049 / 200000 : Rat) ≤ w.v_tv_auto ∧ w.v_tv_auto ≤ (47865075315126051 / 200000 : Rat)) ↔ ((47865075315126049 / 200000 : Rat) ≤ ((w.v_auto_ebit1t_term - ((w.v_rf / w.v_roic_term) * w.v_auto_ebit1t_term)) / (w.v_wacc_term - w.v_rf)) ∧ ((w.v_auto_ebit1t_term - ((w.v_rf / w.v_roic_term) * w.v_auto_ebit1t_term)) / (w.v_wacc_term - w.v_rf)) ≤ (47865075315126051 / 200000 : Rat)) := by
  rw [hr35, hr32, hr29, hr36]
#print axioms Bridges.bridge36
theorem bridge37 (w : State) (hr43 : (w.v_disc_y1 = ((1 / 1 : Rat) / ((1 / 1 : Rat) + w.v_wacc_init)))) (_ : ((1 / 1 : Rat) + w.v_wacc_init) ≠ 0) :
    ((18097013486492587 / 20000000000000000 : Rat) ≤ w.v_disc_y1 ∧ w.v_disc_y1 ≤ (18097013486492589 / 20000000000000000 : Rat)) ↔ ((18097013486492587 / 20000000000000000 : Rat) ≤ ((1 / 1 : Rat) / ((1 / 1 : Rat) + w.v_wacc_init)) ∧ ((1 / 1 : Rat) / ((1 / 1 : Rat) + w.v_wacc_init)) ≤ (18097013486492589 / 20000000000000000 : Rat)) := by
  rw [hr43]
#print axioms Bridges.bridge37
theorem bridge38 (w : State) (hr44 : (w.v_val_op = ((w.v_val_rest + w.v_val_ai) + w.v_val_auto))) :
    ((4207874771445493 / 2000 : Rat) ≤ w.v_val_op ∧ w.v_val_op ≤ (841574954289099 / 400 : Rat)) ↔ ((4207874771445493 / 2000 : Rat) ≤ ((w.v_val_rest + w.v_val_ai) + w.v_val_auto) ∧ ((w.v_val_rest + w.v_val_ai) + w.v_val_auto) ≤ (841574954289099 / 400 : Rat)) := by
  rw [hr44]
#print axioms Bridges.bridge38
theorem bridge39 (w : State) (hr45 : (w.v_val_equity = ((((w.v_val_op - w.v_debt_val) - w.v_minority) + w.v_cash) + w.v_nonop))) (hr44 : (w.v_val_op = ((w.v_val_rest + w.v_val_ai) + w.v_val_auto))) :
    ((4261036771445493 / 2000 : Rat) ≤ w.v_val_equity ∧ w.v_val_equity ≤ (852207354289099 / 400 : Rat)) ↔ ((4261036771445493 / 2000 : Rat) ≤ ((((((w.v_val_rest + w.v_val_ai) + w.v_val_auto) - w.v_debt_val) - w.v_minority) + w.v_cash) + w.v_nonop) ∧ ((((((w.v_val_rest + w.v_val_ai) + w.v_val_auto) - w.v_debt_val) - w.v_minority) + w.v_cash) + w.v_nonop) ≤ (852207354289099 / 400 : Rat)) := by
  rw [hr45, hr44]
#print axioms Bridges.bridge39
theorem bridge40 (w : State) (hr46 : (w.v_vps = (w.v_val_equity / w.v_shares))) (_ : w.v_shares ≠ 0) (hr45 : (w.v_val_equity = ((((w.v_val_op - w.v_debt_val) - w.v_minority) + w.v_cash) + w.v_nonop))) (hr44 : (w.v_val_op = ((w.v_val_rest + w.v_val_ai) + w.v_val_auto))) :
    ((17336792137055473 / 200000000000000 : Rat) ≤ w.v_vps ∧ w.v_vps ≤ (693471685482219 / 8000000000000 : Rat)) ↔ ((17336792137055473 / 200000000000000 : Rat) ≤ (((((((w.v_val_rest + w.v_val_ai) + w.v_val_auto) - w.v_debt_val) - w.v_minority) + w.v_cash) + w.v_nonop) / w.v_shares) ∧ (((((((w.v_val_rest + w.v_val_ai) + w.v_val_auto) - w.v_debt_val) - w.v_minority) + w.v_cash) + w.v_nonop) / w.v_shares) ≤ (693471685482219 / 8000000000000 : Rat)) := by
  rw [hr46, hr45, hr44]
#print axioms Bridges.bridge40
theorem bridge41 (w : State) (hr48 : (w.v_overval_pct = (w.v_price_to_value - (1 / 1 : Rat)))) :
    ((44566582242020967 / 20000000000000000000 : Rat) ≤ w.v_overval_pct ∧ w.v_overval_pct ≤ (44566582242020969 / 20000000000000000000 : Rat)) ↔ ((44566582242020967 / 20000000000000000000 : Rat) ≤ (w.v_price_to_value - (1 / 1 : Rat)) ∧ (w.v_price_to_value - (1 / 1 : Rat)) ≤ (44566582242020969 / 20000000000000000000 : Rat)) := by
  rw [hr48]
#print axioms Bridges.bridge41
theorem bridge42 (w : State) (hr40 : (w.v_invest_cap_base = (((w.v_bv_equity + w.v_bv_debt) - w.v_cash) + w.v_rd_asset))) :
    ((57926350000 / 1 : Rat) ≤ w.v_invest_cap_base ∧ w.v_invest_cap_base ≤ (57926450000 / 1 : Rat)) ↔ ((57926350000 / 1 : Rat) ≤ (((w.v_bv_equity + w.v_bv_debt) - w.v_cash) + w.v_rd_asset) ∧ (((w.v_bv_equity + w.v_bv_debt) - w.v_cash) + w.v_rd_asset) ≤ (57926450000 / 1 : Rat)) := by
  rw [hr40]
#print axioms Bridges.bridge42
theorem bridge43 (w : State) (hr41 : (w.v_roic_base = (((((w.v_rest_rev_base * w.v_rest_om_base) + (w.v_ai_rev_base * w.v_ai_om_now)) + (w.v_auto_rev_base * w.v_auto_om_now)) * ((1 / 1 : Rat) - w.v_tax_eff)) / w.v_invest_cap_base))) (_ : w.v_invest_cap_base ≠ 0) (hr2 : (w.v_rest_om_base = (w.v_rest_ebit_base / w.v_rest_rev_base))) (_ : w.v_rest_rev_base ≠ 0) (hr40 : (w.v_invest_cap_base = (((w.v_bv_equity + w.v_bv_debt) - w.v_cash) + w.v_rd_asset))) (hr1 : (w.v_rest_rev_base = ((w.v_rev_ttm - w.v_ai_rev_base) - w.v_auto_rev_base))) (hr3 : (w.v_rest_ebit_base = (((w.v_ebit_in + w.v_rd_adj) - w.v_ai_ebit_base) - w.v_auto_ebit_base))) (hr8 : (w.v_ai_ebit_base = (w.v_ai_rev_base * w.v_ai_om_now))) (hr9 : (w.v_auto_ebit_base = (w.v_auto_rev_base * w.v_auto_om_now))) (hr4 : (w.v_ai_rev_base = (w.v_ai_mkt_now * w.v_ai_share_now))) (hr5 : (w.v_auto_rev_base = (w.v_auto_mkt_now * w.v_auto_share_now))) :
    ((19320947961551209 / 2000000000000000000 : Rat) ≤ w.v_roic_base ∧ w.v_roic_base ≤ (19320947961551211 / 2000000000000000000 : Rat)) ↔ ((19320947961551209 / 2000000000000000000 : Rat) ≤ (((((((w.v_rev_ttm - (w.v_ai_mkt_now * w.v_ai_share_now)) - (w.v_auto_mkt_now * w.v_auto_share_now)) * ((((w.v_ebit_in + w.v_rd_adj) - ((w.v_ai_mkt_now * w.v_ai_share_now) * w.v_ai_om_now)) - ((w.v_auto_mkt_now * w.v_auto_share_now) * w.v_auto_om_now)) / ((w.v_rev_ttm - (w.v_ai_mkt_now * w.v_ai_share_now)) - (w.v_auto_mkt_now * w.v_auto_share_now)))) + ((w.v_ai_mkt_now * w.v_ai_share_now) * w.v_ai_om_now)) + ((w.v_auto_mkt_now * w.v_auto_share_now) * w.v_auto_om_now)) * ((1 / 1 : Rat) - w.v_tax_eff)) / (((w.v_bv_equity + w.v_bv_debt) - w.v_cash) + w.v_rd_asset)) ∧ (((((((w.v_rev_ttm - (w.v_ai_mkt_now * w.v_ai_share_now)) - (w.v_auto_mkt_now * w.v_auto_share_now)) * ((((w.v_ebit_in + w.v_rd_adj) - ((w.v_ai_mkt_now * w.v_ai_share_now) * w.v_ai_om_now)) - ((w.v_auto_mkt_now * w.v_auto_share_now) * w.v_auto_om_now)) / ((w.v_rev_ttm - (w.v_ai_mkt_now * w.v_ai_share_now)) - (w.v_auto_mkt_now * w.v_auto_share_now)))) + ((w.v_ai_mkt_now * w.v_ai_share_now) * w.v_ai_om_now)) + ((w.v_auto_mkt_now * w.v_auto_share_now) * w.v_auto_om_now)) * ((1 / 1 : Rat) - w.v_tax_eff)) / (((w.v_bv_equity + w.v_bv_debt) - w.v_cash) + w.v_rd_asset)) ≤ (19320947961551211 / 2000000000000000000 : Rat)) := by
  rw [hr41, hr2, hr40, hr1, hr3, hr8, hr9, hr4, hr5]
#print axioms Bridges.bridge43
theorem bridge44 (w : State) (hr42 : (w.v_roic_rest_label = (w.v_rest_ebit1t_base / w.v_invest_cap_base))) (_ : w.v_invest_cap_base ≠ 0) (hr10 : (w.v_rest_ebit1t_base = (w.v_rest_ebit_base * ((1 / 1 : Rat) - w.v_tax_eff)))) (hr40 : (w.v_invest_cap_base = (((w.v_bv_equity + w.v_bv_debt) - w.v_cash) + w.v_rd_asset))) (hr3 : (w.v_rest_ebit_base = (((w.v_ebit_in + w.v_rd_adj) - w.v_ai_ebit_base) - w.v_auto_ebit_base))) (hr8 : (w.v_ai_ebit_base = (w.v_ai_rev_base * w.v_ai_om_now))) (hr9 : (w.v_auto_ebit_base = (w.v_auto_rev_base * w.v_auto_om_now))) (hr4 : (w.v_ai_rev_base = (w.v_ai_mkt_now * w.v_ai_share_now))) (hr5 : (w.v_auto_rev_base = (w.v_auto_mkt_now * w.v_auto_share_now))) :
    ((6634690918130591 / 2000000000000000000 : Rat) ≤ w.v_roic_rest_label ∧ w.v_roic_rest_label ≤ (6634690918130593 / 2000000000000000000 : Rat)) ↔ ((6634690918130591 / 2000000000000000000 : Rat) ≤ (((((w.v_ebit_in + w.v_rd_adj) - ((w.v_ai_mkt_now * w.v_ai_share_now) * w.v_ai_om_now)) - ((w.v_auto_mkt_now * w.v_auto_share_now) * w.v_auto_om_now)) * ((1 / 1 : Rat) - w.v_tax_eff)) / (((w.v_bv_equity + w.v_bv_debt) - w.v_cash) + w.v_rd_asset)) ∧ (((((w.v_ebit_in + w.v_rd_adj) - ((w.v_ai_mkt_now * w.v_ai_share_now) * w.v_ai_om_now)) - ((w.v_auto_mkt_now * w.v_auto_share_now) * w.v_auto_om_now)) * ((1 / 1 : Rat) - w.v_tax_eff)) / (((w.v_bv_equity + w.v_bv_debt) - w.v_cash) + w.v_rd_asset)) ≤ (6634690918130593 / 2000000000000000000 : Rat)) := by
  rw [hr42, hr10, hr40, hr3, hr8, hr9, hr4, hr5]
#print axioms Bridges.bridge44
end Bridges
