import Init
namespace Bridges
set_option maxRecDepth 6000
set_option maxHeartbeats 3000000
structure State where
  v_price_ref : Rat
  v_price_target : Rat
  v_high52 : Rat
  v_low52 : Rat
  v_mktcap : Rat
  v_rev_ttm : Rat
  v_rev_fy2026e : Rat
  v_rev_fy2027e : Rat
  v_rev_fy2028e : Rat
  v_ni_ttm : Rat
  v_ni_fy2025 : Rat
  v_eps_dil_ttm : Rat
  v_eps_fy2026e : Rat
  v_eps_fy2027e : Rat
  v_eps_fy2028e : Rat
  v_cfo_ttm : Rat
  v_fcf_ttm : Rat
  v_assets_lastqtr : Rat
  v_liab_lastqtr : Rat
  v_equity_lastqtr : Rat
  v_wc_ann : Rat
  v_current_ann : Rat
  v_quick_ann : Rat
  v_dps_ttm : Rat
  v_div_yield : Rat
  v_buyback_yield : Rat
  v_net_payout_yield : Rat
  v_pe_ttm : Rat
  v_ps_ttm : Rat
  v_pfcf_ttm : Rat
  v_ev_rev : Rat
  v_ev_fcf : Rat
  v_ev_assets : Rat
  v_pe_fwd : Rat
  v_roe_fy2025 : Rat
  v_roic_fy2025 : Rat
  v_ca_ann : Rat
  v_cl_ann : Rat
  v_qa_ann : Rat
  v_shares_dil_ttm : Rat
  v_avg_equity_fy2025 : Rat
  v_avg_ic_fy2025 : Rat
  v_shares_out : Rat
  v_implied_upside : Rat
theorem bridge0 (w : State) (hr15 : (w.v_mktcap = (w.v_price_ref * w.v_shares_out))) :
    ((1773 / 400 : Rat) ≤ w.v_mktcap ∧ w.v_mktcap ≤ (8867 / 2000 : Rat)) ↔ ((1773 / 400 : Rat) ≤ (w.v_price_ref * w.v_shares_out) ∧ (w.v_price_ref * w.v_shares_out) ≤ (8867 / 2000 : Rat)) := by
  rw [hr15]
#print axioms Bridges.bridge0
theorem bridge1 (w : State) (hr6 : (w.v_eps_dil_ttm = (w.v_ni_ttm / w.v_shares_dil_ttm))) (_ : w.v_shares_dil_ttm ≠ 0) :
    ((619 / 200 : Rat) ≤ w.v_eps_dil_ttm ∧ w.v_eps_dil_ttm ≤ (621 / 200 : Rat)) ↔ ((619 / 200 : Rat) ≤ (w.v_ni_ttm / w.v_shares_dil_ttm) ∧ (w.v_ni_ttm / w.v_shares_dil_ttm) ≤ (621 / 200 : Rat)) := by
  rw [hr6]
#print axioms Bridges.bridge1
theorem bridge2 (w : State) (hr2 : (w.v_wc_ann = (w.v_ca_ann - w.v_cl_ann))) :
    ((62075000000 / 1 : Rat) ≤ w.v_wc_ann ∧ w.v_wc_ann ≤ (62085000000 / 1 : Rat)) ↔ ((62075000000 / 1 : Rat) ≤ (w.v_ca_ann - w.v_cl_ann) ∧ (w.v_ca_ann - w.v_cl_ann) ≤ (62085000000 / 1 : Rat)) := by
  rw [hr2]
#print axioms Bridges.bridge2
theorem bridge3 (w : State) (hr1 : (w.v_current_ann = (w.v_ca_ann / w.v_cl_ann))) (_ : w.v_cl_ann ≠ 0) :
    ((8879 / 2000 : Rat) ≤ w.v_current_ann ∧ w.v_current_ann ≤ (8881 / 2000 : Rat)) ↔ ((8879 / 2000 : Rat) ≤ (w.v_ca_ann / w.v_cl_ann) ∧ (w.v_ca_ann / w.v_cl_ann) ≤ (8881 / 2000 : Rat)) := by
  rw [hr1]
#print axioms Bridges.bridge3
theorem bridge4 (w : State) (hr3 : (w.v_quick_ann = (w.v_qa_ann / w.v_cl_ann))) (_ : w.v_cl_ann ≠ 0) :
    ((7343 / 2000 : Rat) ≤ w.v_quick_ann ∧ w.v_quick_ann ≤ (1469 / 400 : Rat)) ↔ ((7343 / 2000 : Rat) ≤ (w.v_qa_ann / w.v_cl_ann) ∧ (w.v_qa_ann / w.v_cl_ann) ≤ (1469 / 400 : Rat)) := by
  rw [hr3]
#print axioms Bridges.bridge4
theorem bridge5 (w : State) (hr13 : (w.v_div_yield = (w.v_dps_ttm / w.v_price_ref))) (_ : w.v_price_ref ≠ 0) :
    ((3 / 20000 : Rat) ≤ w.v_div_yield ∧ w.v_div_yield ≤ (1 / 4000 : Rat)) ↔ ((3 / 20000 : Rat) ≤ (w.v_dps_ttm / w.v_price_ref) ∧ (w.v_dps_ttm / w.v_price_ref) ≤ (1 / 4000 : Rat)) := by
  rw [hr13]
#print axioms Bridges.bridge5
theorem bridge6 (w : State) (hr14 : (w.v_net_payout_yield = (w.v_div_yield + w.v_buyback_yield))) (hr13 : (w.v_div_yield = (w.v_dps_ttm / w.v_price_ref))) (_ : w.v_price_ref ≠ 0) :
    ((181 / 20000 : Rat) ≤ w.v_net_payout_yield ∧ w.v_net_payout_yield ≤ (183 / 20000 : Rat)) ↔ ((181 / 20000 : Rat) ≤ ((w.v_dps_ttm / w.v_price_ref) + w.v_buyback_yield) ∧ ((w.v_dps_ttm / w.v_price_ref) + w.v_buyback_yield) ≤ (183 / 20000 : Rat)) := by
  rw [hr14, hr13]
#print axioms Bridges.bridge6
theorem bridge7 (w : State) (hr9 : (w.v_pe_ttm = (w.v_price_ref / w.v_eps_dil_ttm))) (_ : w.v_eps_dil_ttm ≠ 0) (hr6 : (w.v_eps_dil_ttm = (w.v_ni_ttm / w.v_shares_dil_ttm))) (_ : w.v_shares_dil_ttm ≠ 0) :
    ((11727 / 200 : Rat) ≤ w.v_pe_ttm ∧ w.v_pe_ttm ≤ (11729 / 200 : Rat)) ↔ ((11727 / 200 : Rat) ≤ (w.v_price_ref / (w.v_ni_ttm / w.v_shares_dil_ttm)) ∧ (w.v_price_ref / (w.v_ni_ttm / w.v_shares_dil_ttm)) ≤ (11729 / 200 : Rat)) := by
  rw [hr9, hr6]
#print axioms Bridges.bridge7
theorem bridge8 (w : State) (hr11 : (w.v_ps_ttm = (w.v_mktcap / w.v_rev_ttm))) (_ : w.v_rev_ttm ≠ 0) (hr15 : (w.v_mktcap = (w.v_price_ref * w.v_shares_out))) :
    ((6053 / 200 : Rat) ≤ w.v_ps_ttm ∧ w.v_ps_ttm ≤ (1211 / 40 : Rat)) ↔ ((6053 / 200 : Rat) ≤ ((w.v_price_ref * w.v_shares_out) / w.v_rev_ttm) ∧ ((w.v_price_ref * w.v_shares_out) / w.v_rev_ttm) ≤ (1211 / 40 : Rat)) := by
  rw [hr11, hr15]
#print axioms Bridges.bridge8
theorem bridge9 (w : State) (hr12 : (w.v_pfcf_ttm = (w.v_mktcap / w.v_fcf_ttm))) (_ : w.v_fcf_ttm ≠ 0) (hr15 : (w.v_mktcap = (w.v_price_ref * w.v_shares_out))) :
    ((12477 / 200 : Rat) ≤ w.v_pfcf_ttm ∧ w.v_pfcf_ttm ≤ (12479 / 200 : Rat)) ↔ ((12477 / 200 : Rat) ≤ ((w.v_price_ref * w.v_shares_out) / w.v_fcf_ttm) ∧ ((w.v_price_ref * w.v_shares_out) / w.v_fcf_ttm) ≤ (12479 / 200 : Rat)) := by
  rw [hr12, hr15]
#print axioms Bridges.bridge9
theorem bridge10 (w : State) (hr10 : (w.v_pe_fwd = (w.v_price_ref / w.v_eps_fy2026e))) (_ : w.v_eps_fy2026e ≠ 0) :
    ((8327 / 200 : Rat) ≤ w.v_pe_fwd ∧ w.v_pe_fwd ≤ (8329 / 200 : Rat)) ↔ ((8327 / 200 : Rat) ≤ (w.v_price_ref / w.v_eps_fy2026e) ∧ (w.v_price_ref / w.v_eps_fy2026e) ≤ (8329 / 200 : Rat)) := by
  rw [hr10]
#print axioms Bridges.bridge10
theorem bridge11 (w : State) (hr7 : (w.v_roe_fy2025 = (w.v_ni_fy2025 / w.v_avg_equity_fy2025))) (_ : w.v_avg_equity_fy2025 ≠ 0) :
    ((2383 / 2000 : Rat) ≤ w.v_roe_fy2025 ∧ w.v_roe_fy2025 ≤ (477 / 400 : Rat)) ↔ ((2383 / 2000 : Rat) ≤ (w.v_ni_fy2025 / w.v_avg_equity_fy2025) ∧ (w.v_ni_fy2025 / w.v_avg_equity_fy2025) ≤ (477 / 400 : Rat)) := by
  rw [hr7]
#print axioms Bridges.bridge11
theorem bridge12 (w : State) (hr8 : (w.v_roic_fy2025 = (w.v_ni_fy2025 / w.v_avg_ic_fy2025))) (_ : w.v_avg_ic_fy2025 ≠ 0) :
    ((2029 / 2000 : Rat) ≤ w.v_roic_fy2025 ∧ w.v_roic_fy2025 ≤ (2031 / 2000 : Rat)) ↔ ((2029 / 2000 : Rat) ≤ (w.v_ni_fy2025 / w.v_avg_ic_fy2025) ∧ (w.v_ni_fy2025 / w.v_avg_ic_fy2025) ≤ (2031 / 2000 : Rat)) := by
  rw [hr8]
#print axioms Bridges.bridge12
end Bridges
