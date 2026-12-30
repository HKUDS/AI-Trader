import Init
namespace Bridges
set_option maxRecDepth 6000
set_option maxHeartbeats 3000000
structure State where
  v_tp : Rat
  v_pex : Rat
  v_price : Rat
  v_mktcap : Rat
  v_divyield_cur : Rat
  v_thr_buy : Rat
  v_guide_4qfy27_rev : Rat
  v_guide_fy28_g_prior : Rat
  v_rubin_q1_rev : Rat
  v_cloud_backlog : Rat
  v_gm_fy28_hi : Rat
  v_sales_fy27 : Rat
  v_sales_fy28 : Rat
  v_sales_yoy_fy28 : Rat
  v_gp_fy27 : Rat
  v_gp_fy28 : Rat
  v_ebitda_fy26 : Rat
  v_ebitda_fy27 : Rat
  v_ebitda_mgn_fy27 : Rat
  v_np_fy26 : Rat
  v_np_fy27 : Rat
  v_nm_fy27 : Rat
  v_fcf_fy27 : Rat
  v_fcfy_fy27 : Rat
  v_pe_fy26 : Rat
  v_pe_fy27 : Rat
  v_pe_fy28 : Rat
  v_fwd_pe_cur : Rat
  v_roe_fy26 : Rat
  v_roe_cur : Rat
  v_intcov_fy26 : Rat
  v_intcov_fy27 : Rat
  v_eps_cy27 : Rat
  v_shares_out : Rat
  v_gm_fy27 : Rat
  v_gm_fy28 : Rat
theorem bridge0 (w : State) (hr7 : (w.v_tp = (w.v_pex * w.v_eps_cy27))) :
    ((39999 / 200 : Rat) ≤ w.v_tp ∧ w.v_tp ≤ (40001 / 200 : Rat)) ↔ ((39999 / 200 : Rat) ≤ (w.v_pex * w.v_eps_cy27) ∧ (w.v_pex * w.v_eps_cy27) ≤ (40001 / 200 : Rat)) := by
  rw [hr7]
#print axioms Bridges.bridge0
theorem bridge1 (w : State) (hr8 : (w.v_mktcap = (w.v_price * w.v_shares_out))) :
    ((3031165000000 / 1 : Rat) ≤ w.v_mktcap ∧ w.v_mktcap ≤ (3031175000000 / 1 : Rat)) ↔ ((3031165000000 / 1 : Rat) ≤ (w.v_price * w.v_shares_out) ∧ (w.v_price * w.v_shares_out) ≤ (3031175000000 / 1 : Rat)) := by
  rw [hr8]
#print axioms Bridges.bridge1
theorem bridge2 (w : State) (hr3 : (w.v_sales_yoy_fy28 = ((w.v_sales_fy28 / w.v_sales_fy27) - (1 / 1 : Rat)))) (_ : w.v_sales_fy27 ≠ 0) :
    ((1459 / 2000 : Rat) ≤ w.v_sales_yoy_fy28 ∧ w.v_sales_yoy_fy28 ≤ (1461 / 2000 : Rat)) ↔ ((1459 / 2000 : Rat) ≤ ((w.v_sales_fy28 / w.v_sales_fy27) - (1 / 1 : Rat)) ∧ ((w.v_sales_fy28 / w.v_sales_fy27) - (1 / 1 : Rat)) ≤ (1461 / 2000 : Rat)) := by
  rw [hr3]
#print axioms Bridges.bridge2
theorem bridge3 (w : State) (hr4 : (w.v_ebitda_mgn_fy27 = (w.v_ebitda_fy27 / w.v_sales_fy27))) (_ : w.v_sales_fy27 ≠ 0) :
    ((1329 / 2000 : Rat) ≤ w.v_ebitda_mgn_fy27 ∧ w.v_ebitda_mgn_fy27 ≤ (1331 / 2000 : Rat)) ↔ ((1329 / 2000 : Rat) ≤ (w.v_ebitda_fy27 / w.v_sales_fy27) ∧ (w.v_ebitda_fy27 / w.v_sales_fy27) ≤ (1331 / 2000 : Rat)) := by
  rw [hr4]
#print axioms Bridges.bridge3
theorem bridge4 (w : State) (hr5 : (w.v_nm_fy27 = (w.v_np_fy27 / w.v_sales_fy27))) (_ : w.v_sales_fy27 ≠ 0) :
    ((1099 / 2000 : Rat) ≤ w.v_nm_fy27 ∧ w.v_nm_fy27 ≤ (1101 / 2000 : Rat)) ↔ ((1099 / 2000 : Rat) ≤ (w.v_np_fy27 / w.v_sales_fy27) ∧ (w.v_np_fy27 / w.v_sales_fy27) ≤ (1101 / 2000 : Rat)) := by
  rw [hr5]
#print axioms Bridges.bridge4
theorem bridge5 (w : State) (hr6 : (w.v_fcfy_fy27 = (w.v_fcf_fy27 / w.v_mktcap))) (_ : w.v_mktcap ≠ 0) (hr8 : (w.v_mktcap = (w.v_price * w.v_shares_out))) :
    ((119 / 2000 : Rat) ≤ w.v_fcfy_fy27 ∧ w.v_fcfy_fy27 ≤ (121 / 2000 : Rat)) ↔ ((119 / 2000 : Rat) ≤ (w.v_fcf_fy27 / (w.v_price * w.v_shares_out)) ∧ (w.v_fcf_fy27 / (w.v_price * w.v_shares_out)) ≤ (121 / 2000 : Rat)) := by
  rw [hr6, hr8]
#print axioms Bridges.bridge5
end Bridges
