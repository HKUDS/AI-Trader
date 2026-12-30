import Init
namespace Bridges
set_option maxRecDepth 6000
set_option maxHeartbeats 3000000
structure State where
  v_rev_2026 : Rat
  v_rev_2035 : Rat
  v_cogs_2026 : Rat
  v_da_2026 : Rat
  v_dep_2026 : Rat
  v_amort_2026 : Rat
  v_gp_2026 : Rat
  v_rd_2026 : Rat
  v_sga_2026 : Rat
  v_totalopex_2026 : Rat
  v_ebit_2026 : Rat
  v_intinc_2026 : Rat
  v_intexp_2026 : Rat
  v_othinc_2026 : Rat
  v_pretax_2026 : Rat
  v_tax_2026 : Rat
  v_ni_2026 : Rat
  v_eps_2026 : Rat
  v_was_2026 : Rat
  v_ebita_2025 : Rat
  v_ebita_2026 : Rat
  v_leaseint_2026 : Rat
  v_adjtax_2025 : Rat
  v_deferred_2025 : Rat
  v_noplat_2025 : Rat
  v_noplat_2026 : Rat
  v_noplat_2035 : Rat
  v_ic_2025 : Rat
  v_ic_2026 : Rat
  v_ic_beg_2026 : Rat
  v_fcf_2026 : Rat
  v_ep_2026 : Rat
  v_cfo_2025 : Rat
  v_fcf_2025_peer : Rat
  v_cfo_2027 : Rat
  v_cash_beg_2027 : Rat
  v_cash_end_2027 : Rat
  v_excess_cash : Rat
  v_tca_2026 : Rat
  v_tcl_2026 : Rat
  v_inv_2026 : Rat
  v_cash_2026 : Rat
  v_mktsec_bs_2026 : Rat
  v_ta_2026 : Rat
  v_tl_2026 : Rat
  v_teq_2026 : Rat
  v_stdebt_2026 : Rat
  v_ltd_2026 : Rat
  v_common_2025 : Rat
  v_aoci_2025 : Rat
  v_re_2025 : Rat
  v_teq_2025 : Rat
  v_cur_ratio_2026 : Rat
  v_quick_ratio_2026 : Rat
  v_cash_ratio_2026 : Rat
  v_dta_ratio_2026 : Rat
  v_invturn_2025 : Rat
  v_cogs_2025 : Rat
  v_beta : Rat
  v_shares_wacc : Rat
  v_price_10149 : Rat
  v_mve : Rat
  v_pvleases : Rat
  v_mvdebt : Rat
  v_mvfirm : Rat
  v_pv_2026 : Rat
  v_pv_2027 : Rat
  v_pv_2028 : Rat
  v_pv_2029 : Rat
  v_pv_2030 : Rat
  v_pv_2031 : Rat
  v_pv_2032 : Rat
  v_pv_2033 : Rat
  v_pv_2034 : Rat
  v_pv_2035 : Rat
  v_voa_dcf : Rat
  v_mktsec_adj : Rat
  v_debt_adj : Rat
  v_othltliab_adj : Rat
  v_esop_adj : Rat
  v_eqval : Rat
  v_shares_dcf : Rat
  v_iv_lastfye : Rat
  v_implied_today : Rat
  v_pv_ep_total : Rat
  v_voa_ep : Rat
  v_pe_cv : Rat
  v_fut_price : Rat
  v_iv_ddm_lastfye : Rat
  v_implied_ddm : Rat
  v_pe_semi_avg : Rat
  v_semi_val_26 : Rat
  v_mag7_val_26 : Rat
  v_price_101 : Rat
  v_target_152 : Rat
  v_mktcap_p1 : Rat
  v_mktcap_p12 : Rat
  v_dps_text : Rat
  v_pe_ttm_key : Rat
  v_ps_ttm_key : Rat
  v_growth5_rel : Rat
  v_options : Rat
  v_maturity : Rat
  v_esop_exercised : Rat
  v_shares_sched_2026 : Rat
  v_debt_mat_total : Rat
  v_mat_2026 : Rat
  v_mat_2028 : Rat
  v_mat_2030 : Rat
  v_mat_2031 : Rat
  v_mat_2040 : Rat
  v_mat_2050 : Rat
  v_mat_2060 : Rat
theorem bridge0 (w : State) (hr1 : (w.v_gp_2026 = ((w.v_rev_2026 - w.v_cogs_2026) - w.v_da_2026))) :
    ((169332500000 / 1 : Rat) ≤ w.v_gp_2026 ∧ w.v_gp_2026 ≤ (169333500000 / 1 : Rat)) ↔ ((169332500000 / 1 : Rat) ≤ ((w.v_rev_2026 - w.v_cogs_2026) - w.v_da_2026) ∧ ((w.v_rev_2026 - w.v_cogs_2026) - w.v_da_2026) ≤ (169333500000 / 1 : Rat)) := by
  rw [hr1]
#print axioms Bridges.bridge0
theorem bridge1 (w : State) (hr2 : (w.v_totalopex_2026 = (w.v_rd_2026 + w.v_sga_2026))) :
    ((48024500000 / 1 : Rat) ≤ w.v_totalopex_2026 ∧ w.v_totalopex_2026 ≤ (48025500000 / 1 : Rat)) ↔ ((48024500000 / 1 : Rat) ≤ (w.v_rd_2026 + w.v_sga_2026) ∧ (w.v_rd_2026 + w.v_sga_2026) ≤ (48025500000 / 1 : Rat)) := by
  rw [hr2]
#print axioms Bridges.bridge1
theorem bridge2 (w : State) (hr3 : (w.v_ebit_2026 = (w.v_gp_2026 - w.v_totalopex_2026))) (hr1 : (w.v_gp_2026 = ((w.v_rev_2026 - w.v_cogs_2026) - w.v_da_2026))) (hr2 : (w.v_totalopex_2026 = (w.v_rd_2026 + w.v_sga_2026))) :
    ((121307500000 / 1 : Rat) ≤ w.v_ebit_2026 ∧ w.v_ebit_2026 ≤ (121308500000 / 1 : Rat)) ↔ ((121307500000 / 1 : Rat) ≤ (((w.v_rev_2026 - w.v_cogs_2026) - w.v_da_2026) - (w.v_rd_2026 + w.v_sga_2026)) ∧ (((w.v_rev_2026 - w.v_cogs_2026) - w.v_da_2026) - (w.v_rd_2026 + w.v_sga_2026)) ≤ (121308500000 / 1 : Rat)) := by
  rw [hr3, hr1, hr2]
#print axioms Bridges.bridge2
theorem bridge3 (w : State) (hr4 : (w.v_othinc_2026 = (w.v_intinc_2026 - w.v_intexp_2026))) :
    ((1396500000 / 1 : Rat) ≤ w.v_othinc_2026 ∧ w.v_othinc_2026 ≤ (1397500000 / 1 : Rat)) ↔ ((1396500000 / 1 : Rat) ≤ (w.v_intinc_2026 - w.v_intexp_2026) ∧ (w.v_intinc_2026 - w.v_intexp_2026) ≤ (1397500000 / 1 : Rat)) := by
  rw [hr4]
#print axioms Bridges.bridge3
theorem bridge4 (w : State) (hr5 : (w.v_pretax_2026 = (w.v_ebit_2026 + w.v_othinc_2026))) (hr3 : (w.v_ebit_2026 = (w.v_gp_2026 - w.v_totalopex_2026))) (hr4 : (w.v_othinc_2026 = (w.v_intinc_2026 - w.v_intexp_2026))) (hr1 : (w.v_gp_2026 = ((w.v_rev_2026 - w.v_cogs_2026) - w.v_da_2026))) (hr2 : (w.v_totalopex_2026 = (w.v_rd_2026 + w.v_sga_2026))) :
    ((122704500000 / 1 : Rat) ≤ w.v_pretax_2026 ∧ w.v_pretax_2026 ≤ (122705500000 / 1 : Rat)) ↔ ((122704500000 / 1 : Rat) ≤ ((((w.v_rev_2026 - w.v_cogs_2026) - w.v_da_2026) - (w.v_rd_2026 + w.v_sga_2026)) + (w.v_intinc_2026 - w.v_intexp_2026)) ∧ ((((w.v_rev_2026 - w.v_cogs_2026) - w.v_da_2026) - (w.v_rd_2026 + w.v_sga_2026)) + (w.v_intinc_2026 - w.v_intexp_2026)) ≤ (122705500000 / 1 : Rat)) := by
  rw [hr5, hr3, hr4, hr1, hr2]
#print axioms Bridges.bridge4
theorem bridge5 (w : State) (hr6 : (w.v_ni_2026 = (w.v_pretax_2026 - w.v_tax_2026))) (hr5 : (w.v_pretax_2026 = (w.v_ebit_2026 + w.v_othinc_2026))) (hr3 : (w.v_ebit_2026 = (w.v_gp_2026 - w.v_totalopex_2026))) (hr4 : (w.v_othinc_2026 = (w.v_intinc_2026 - w.v_intexp_2026))) (hr1 : (w.v_gp_2026 = ((w.v_rev_2026 - w.v_cogs_2026) - w.v_da_2026))) (hr2 : (w.v_totalopex_2026 = (w.v_rd_2026 + w.v_sga_2026))) :
    ((100372500000 / 1 : Rat) ≤ w.v_ni_2026 ∧ w.v_ni_2026 ≤ (100373500000 / 1 : Rat)) ↔ ((100372500000 / 1 : Rat) ≤ (((((w.v_rev_2026 - w.v_cogs_2026) - w.v_da_2026) - (w.v_rd_2026 + w.v_sga_2026)) + (w.v_intinc_2026 - w.v_intexp_2026)) - w.v_tax_2026) ∧ (((((w.v_rev_2026 - w.v_cogs_2026) - w.v_da_2026) - (w.v_rd_2026 + w.v_sga_2026)) + (w.v_intinc_2026 - w.v_intexp_2026)) - w.v_tax_2026) ≤ (100373500000 / 1 : Rat)) := by
  rw [hr6, hr5, hr3, hr4, hr1, hr2]
#print axioms Bridges.bridge5
theorem bridge6 (w : State) (hr7 : (w.v_eps_2026 = (w.v_ni_2026 / w.v_was_2026))) (_ : w.v_was_2026 ≠ 0) (hr6 : (w.v_ni_2026 = (w.v_pretax_2026 - w.v_tax_2026))) (hr5 : (w.v_pretax_2026 = (w.v_ebit_2026 + w.v_othinc_2026))) (hr3 : (w.v_ebit_2026 = (w.v_gp_2026 - w.v_totalopex_2026))) (hr4 : (w.v_othinc_2026 = (w.v_intinc_2026 - w.v_intexp_2026))) (hr1 : (w.v_gp_2026 = ((w.v_rev_2026 - w.v_cogs_2026) - w.v_da_2026))) (hr2 : (w.v_totalopex_2026 = (w.v_rd_2026 + w.v_sga_2026))) :
    ((163 / 40 : Rat) ≤ w.v_eps_2026 ∧ w.v_eps_2026 ≤ (817 / 200 : Rat)) ↔ ((163 / 40 : Rat) ≤ ((((((w.v_rev_2026 - w.v_cogs_2026) - w.v_da_2026) - (w.v_rd_2026 + w.v_sga_2026)) + (w.v_intinc_2026 - w.v_intexp_2026)) - w.v_tax_2026) / w.v_was_2026) ∧ ((((((w.v_rev_2026 - w.v_cogs_2026) - w.v_da_2026) - (w.v_rd_2026 + w.v_sga_2026)) + (w.v_intinc_2026 - w.v_intexp_2026)) - w.v_tax_2026) / w.v_was_2026) ≤ (817 / 200 : Rat)) := by
  rw [hr7, hr6, hr5, hr3, hr4, hr1, hr2]
#print axioms Bridges.bridge6
theorem bridge7 (w : State) (hr15 : (w.v_ebita_2026 = ((((((w.v_rev_2026 - w.v_cogs_2026) - w.v_sga_2026) - w.v_dep_2026) - w.v_amort_2026) - w.v_rd_2026) + w.v_leaseint_2026))) :
    ((121720500000 / 1 : Rat) ≤ w.v_ebita_2026 ∧ w.v_ebita_2026 ≤ (121721500000 / 1 : Rat)) ↔ ((121720500000 / 1 : Rat) ≤ ((((((w.v_rev_2026 - w.v_cogs_2026) - w.v_sga_2026) - w.v_dep_2026) - w.v_amort_2026) - w.v_rd_2026) + w.v_leaseint_2026) ∧ ((((((w.v_rev_2026 - w.v_cogs_2026) - w.v_sga_2026) - w.v_dep_2026) - w.v_amort_2026) - w.v_rd_2026) + w.v_leaseint_2026) ≤ (121721500000 / 1 : Rat)) := by
  rw [hr15]
#print axioms Bridges.bridge7
theorem bridge8 (w : State) (hr16 : (w.v_noplat_2025 = ((w.v_ebita_2025 - w.v_adjtax_2025) + w.v_deferred_2025))) :
    ((80048500000 / 1 : Rat) ≤ w.v_noplat_2025 ∧ w.v_noplat_2025 ≤ (80049500000 / 1 : Rat)) ↔ ((80048500000 / 1 : Rat) ≤ ((w.v_ebita_2025 - w.v_adjtax_2025) + w.v_deferred_2025) ∧ ((w.v_ebita_2025 - w.v_adjtax_2025) + w.v_deferred_2025) ≤ (80049500000 / 1 : Rat)) := by
  rw [hr16]
#print axioms Bridges.bridge8
theorem bridge9 (w : State) (hr17 : (w.v_fcf_2026 = (w.v_noplat_2026 - (w.v_ic_2026 - w.v_ic_2025)))) :
    ((74056500000 / 1 : Rat) ≤ w.v_fcf_2026 ∧ w.v_fcf_2026 ≤ (74057500000 / 1 : Rat)) ↔ ((74056500000 / 1 : Rat) ≤ (w.v_noplat_2026 - (w.v_ic_2026 - w.v_ic_2025)) ∧ (w.v_noplat_2026 - (w.v_ic_2026 - w.v_ic_2025)) ≤ (74057500000 / 1 : Rat)) := by
  rw [hr17]
#print axioms Bridges.bridge9
theorem bridge10 (w : State) (hr41 : (w.v_ta_2026 = (w.v_tl_2026 + w.v_teq_2026))) :
    ((254080500000 / 1 : Rat) ≤ w.v_ta_2026 ∧ w.v_ta_2026 ≤ (254081500000 / 1 : Rat)) ↔ ((254080500000 / 1 : Rat) ≤ (w.v_tl_2026 + w.v_teq_2026) ∧ (w.v_tl_2026 + w.v_teq_2026) ≤ (254081500000 / 1 : Rat)) := by
  rw [hr41]
#print axioms Bridges.bridge10
theorem bridge11 (w : State) (hr42 : (w.v_teq_2025 = ((w.v_common_2025 + w.v_aoci_2025) + w.v_re_2025))) :
    ((79326500000 / 1 : Rat) ≤ w.v_teq_2025 ∧ w.v_teq_2025 ≤ (79327500000 / 1 : Rat)) ↔ ((79326500000 / 1 : Rat) ≤ ((w.v_common_2025 + w.v_aoci_2025) + w.v_re_2025) ∧ ((w.v_common_2025 + w.v_aoci_2025) + w.v_re_2025) ≤ (79327500000 / 1 : Rat)) := by
  rw [hr42]
#print axioms Bridges.bridge11
theorem bridge12 (w : State) (hr38 : (w.v_cur_ratio_2026 = (w.v_tca_2026 / w.v_tcl_2026))) (_ : w.v_tcl_2026 ≠ 0) :
    ((981 / 200 : Rat) ≤ w.v_cur_ratio_2026 ∧ w.v_cur_ratio_2026 ≤ (983 / 200 : Rat)) ↔ ((981 / 200 : Rat) ≤ (w.v_tca_2026 / w.v_tcl_2026) ∧ (w.v_tca_2026 / w.v_tcl_2026) ≤ (983 / 200 : Rat)) := by
  rw [hr38]
#print axioms Bridges.bridge12
theorem bridge13 (w : State) (hr39 : (w.v_quick_ratio_2026 = ((w.v_tca_2026 - w.v_inv_2026) / w.v_tcl_2026))) (_ : w.v_tcl_2026 ≠ 0) :
    ((851 / 200 : Rat) ≤ w.v_quick_ratio_2026 ∧ w.v_quick_ratio_2026 ≤ (853 / 200 : Rat)) ↔ ((851 / 200 : Rat) ≤ ((w.v_tca_2026 - w.v_inv_2026) / w.v_tcl_2026) ∧ ((w.v_tca_2026 - w.v_inv_2026) / w.v_tcl_2026) ≤ (853 / 200 : Rat)) := by
  rw [hr39]
#print axioms Bridges.bridge13
theorem bridge14 (w : State) (hr40 : (w.v_dta_ratio_2026 = ((w.v_stdebt_2026 + w.v_ltd_2026) / w.v_ta_2026))) (_ : w.v_ta_2026 ≠ 0) (hr41 : (w.v_ta_2026 = (w.v_tl_2026 + w.v_teq_2026))) :
    ((13 / 200 : Rat) ≤ w.v_dta_ratio_2026 ∧ w.v_dta_ratio_2026 ≤ (3 / 40 : Rat)) ↔ ((13 / 200 : Rat) ≤ ((w.v_stdebt_2026 + w.v_ltd_2026) / (w.v_tl_2026 + w.v_teq_2026)) ∧ ((w.v_stdebt_2026 + w.v_ltd_2026) / (w.v_tl_2026 + w.v_teq_2026)) ≤ (3 / 40 : Rat)) := by
  rw [hr40, hr41]
#print axioms Bridges.bridge14
theorem bridge15 (w : State) (hr31 : (w.v_mve = (w.v_shares_wacc * w.v_price_10149))) :
    ((2484170500000 / 1 : Rat) ≤ w.v_mve ∧ w.v_mve ≤ (2484171500000 / 1 : Rat)) ↔ ((2484170500000 / 1 : Rat) ≤ (w.v_shares_wacc * w.v_price_10149) ∧ (w.v_shares_wacc * w.v_price_10149) ≤ (2484171500000 / 1 : Rat)) := by
  rw [hr31]
#print axioms Bridges.bridge15
theorem bridge16 (w : State) (hr32 : (w.v_mvdebt = (w.v_debt_adj + w.v_pvleases))) :
    ((9981500000 / 1 : Rat) ≤ w.v_mvdebt ∧ w.v_mvdebt ≤ (9982500000 / 1 : Rat)) ↔ ((9981500000 / 1 : Rat) ≤ (w.v_debt_adj + w.v_pvleases) ∧ (w.v_debt_adj + w.v_pvleases) ≤ (9982500000 / 1 : Rat)) := by
  rw [hr32]
#print axioms Bridges.bridge16
theorem bridge17 (w : State) (hr33 : (w.v_mvfirm = (w.v_mve + w.v_mvdebt))) (hr31 : (w.v_mve = (w.v_shares_wacc * w.v_price_10149))) (hr32 : (w.v_mvdebt = (w.v_debt_adj + w.v_pvleases))) :
    ((2494152500000 / 1 : Rat) ≤ w.v_mvfirm ∧ w.v_mvfirm ≤ (2494153500000 / 1 : Rat)) ↔ ((2494152500000 / 1 : Rat) ≤ ((w.v_shares_wacc * w.v_price_10149) + (w.v_debt_adj + w.v_pvleases)) ∧ ((w.v_shares_wacc * w.v_price_10149) + (w.v_debt_adj + w.v_pvleases)) ≤ (2494153500000 / 1 : Rat)) := by
  rw [hr33, hr31, hr32]
#print axioms Bridges.bridge17
theorem bridge18 (w : State) (hr26 : (w.v_voa_dcf = (((((((((w.v_pv_2026 + w.v_pv_2027) + w.v_pv_2028) + w.v_pv_2029) + w.v_pv_2030) + w.v_pv_2031) + w.v_pv_2032) + w.v_pv_2033) + w.v_pv_2034) + w.v_pv_2035))) :
    ((3682031500000 / 1 : Rat) ≤ w.v_voa_dcf ∧ w.v_voa_dcf ≤ (3682032500000 / 1 : Rat)) ↔ ((3682031500000 / 1 : Rat) ≤ (((((((((w.v_pv_2026 + w.v_pv_2027) + w.v_pv_2028) + w.v_pv_2029) + w.v_pv_2030) + w.v_pv_2031) + w.v_pv_2032) + w.v_pv_2033) + w.v_pv_2034) + w.v_pv_2035) ∧ (((((((((w.v_pv_2026 + w.v_pv_2027) + w.v_pv_2028) + w.v_pv_2029) + w.v_pv_2030) + w.v_pv_2031) + w.v_pv_2032) + w.v_pv_2033) + w.v_pv_2034) + w.v_pv_2035) ≤ (3682032500000 / 1 : Rat)) := by
  rw [hr26]
#print axioms Bridges.bridge18
theorem bridge19 (w : State) (hr24 : (w.v_eqval = (((((w.v_voa_dcf + w.v_excess_cash) + w.v_mktsec_adj) - w.v_debt_adj) - w.v_othltliab_adj) - w.v_esop_adj))) (hr26 : (w.v_voa_dcf = (((((((((w.v_pv_2026 + w.v_pv_2027) + w.v_pv_2028) + w.v_pv_2029) + w.v_pv_2030) + w.v_pv_2031) + w.v_pv_2032) + w.v_pv_2033) + w.v_pv_2034) + w.v_pv_2035))) :
    ((3690169500000 / 1 : Rat) ≤ w.v_eqval ∧ w.v_eqval ≤ (3690170500000 / 1 : Rat)) ↔ ((3690169500000 / 1 : Rat) ≤ ((((((((((((((w.v_pv_2026 + w.v_pv_2027) + w.v_pv_2028) + w.v_pv_2029) + w.v_pv_2030) + w.v_pv_2031) + w.v_pv_2032) + w.v_pv_2033) + w.v_pv_2034) + w.v_pv_2035) + w.v_excess_cash) + w.v_mktsec_adj) - w.v_debt_adj) - w.v_othltliab_adj) - w.v_esop_adj) ∧ ((((((((((((((w.v_pv_2026 + w.v_pv_2027) + w.v_pv_2028) + w.v_pv_2029) + w.v_pv_2030) + w.v_pv_2031) + w.v_pv_2032) + w.v_pv_2033) + w.v_pv_2034) + w.v_pv_2035) + w.v_excess_cash) + w.v_mktsec_adj) - w.v_debt_adj) - w.v_othltliab_adj) - w.v_esop_adj) ≤ (3690170500000 / 1 : Rat)) := by
  rw [hr24, hr26]
#print axioms Bridges.bridge19
theorem bridge20 (w : State) (hr25 : (w.v_iv_lastfye = (w.v_eqval / w.v_shares_dcf))) (_ : w.v_shares_dcf ≠ 0) (hr24 : (w.v_eqval = (((((w.v_voa_dcf + w.v_excess_cash) + w.v_mktsec_adj) - w.v_debt_adj) - w.v_othltliab_adj) - w.v_esop_adj))) (hr26 : (w.v_voa_dcf = (((((((((w.v_pv_2026 + w.v_pv_2027) + w.v_pv_2028) + w.v_pv_2029) + w.v_pv_2030) + w.v_pv_2031) + w.v_pv_2032) + w.v_pv_2033) + w.v_pv_2034) + w.v_pv_2035))) :
    ((29807 / 200 : Rat) ≤ w.v_iv_lastfye ∧ w.v_iv_lastfye ≤ (29809 / 200 : Rat)) ↔ ((29807 / 200 : Rat) ≤ (((((((((((((((w.v_pv_2026 + w.v_pv_2027) + w.v_pv_2028) + w.v_pv_2029) + w.v_pv_2030) + w.v_pv_2031) + w.v_pv_2032) + w.v_pv_2033) + w.v_pv_2034) + w.v_pv_2035) + w.v_excess_cash) + w.v_mktsec_adj) - w.v_debt_adj) - w.v_othltliab_adj) - w.v_esop_adj) / w.v_shares_dcf) ∧ (((((((((((((((w.v_pv_2026 + w.v_pv_2027) + w.v_pv_2028) + w.v_pv_2029) + w.v_pv_2030) + w.v_pv_2031) + w.v_pv_2032) + w.v_pv_2033) + w.v_pv_2034) + w.v_pv_2035) + w.v_excess_cash) + w.v_mktsec_adj) - w.v_debt_adj) - w.v_othltliab_adj) - w.v_esop_adj) / w.v_shares_dcf) ≤ (29809 / 200 : Rat)) := by
  rw [hr25, hr24, hr26]
#print axioms Bridges.bridge20
theorem bridge21 (w : State) (hr46 : (w.v_semi_val_26 = (w.v_pe_semi_avg * w.v_eps_2026))) (hr7 : (w.v_eps_2026 = (w.v_ni_2026 / w.v_was_2026))) (_ : w.v_was_2026 ≠ 0) (hr6 : (w.v_ni_2026 = (w.v_pretax_2026 - w.v_tax_2026))) (hr5 : (w.v_pretax_2026 = (w.v_ebit_2026 + w.v_othinc_2026))) (hr3 : (w.v_ebit_2026 = (w.v_gp_2026 - w.v_totalopex_2026))) (hr4 : (w.v_othinc_2026 = (w.v_intinc_2026 - w.v_intexp_2026))) (hr1 : (w.v_gp_2026 = ((w.v_rev_2026 - w.v_cogs_2026) - w.v_da_2026))) (hr2 : (w.v_totalopex_2026 = (w.v_rd_2026 + w.v_sga_2026))) :
    ((12977 / 200 : Rat) ≤ w.v_semi_val_26 ∧ w.v_semi_val_26 ≤ (12979 / 200 : Rat)) ↔ ((12977 / 200 : Rat) ≤ (w.v_pe_semi_avg * ((((((w.v_rev_2026 - w.v_cogs_2026) - w.v_da_2026) - (w.v_rd_2026 + w.v_sga_2026)) + (w.v_intinc_2026 - w.v_intexp_2026)) - w.v_tax_2026) / w.v_was_2026)) ∧ (w.v_pe_semi_avg * ((((((w.v_rev_2026 - w.v_cogs_2026) - w.v_da_2026) - (w.v_rd_2026 + w.v_sga_2026)) + (w.v_intinc_2026 - w.v_intexp_2026)) - w.v_tax_2026) / w.v_was_2026)) ≤ (12979 / 200 : Rat)) := by
  rw [hr46, hr7, hr6, hr5, hr3, hr4, hr1, hr2]
#print axioms Bridges.bridge21
theorem bridge22 (w : State) (hr44 : (w.v_esop_exercised = (w.v_options / w.v_maturity))) (_ : w.v_maturity ≠ 0) :
    ((543500000 / 1 : Rat) ≤ w.v_esop_exercised ∧ w.v_esop_exercised ≤ (544500000 / 1 : Rat)) ↔ ((543500000 / 1 : Rat) ≤ (w.v_options / w.v_maturity) ∧ (w.v_options / w.v_maturity) ≤ (544500000 / 1 : Rat)) := by
  rw [hr44]
#print axioms Bridges.bridge22
theorem bridge23 (w : State) (hr43 : (w.v_debt_mat_total = ((((((w.v_mat_2026 + w.v_mat_2028) + w.v_mat_2030) + w.v_mat_2031) + w.v_mat_2040) + w.v_mat_2050) + w.v_mat_2060))) :
    ((8499500000 / 1 : Rat) ≤ w.v_debt_mat_total ∧ w.v_debt_mat_total ≤ (8500500000 / 1 : Rat)) ↔ ((8499500000 / 1 : Rat) ≤ ((((((w.v_mat_2026 + w.v_mat_2028) + w.v_mat_2030) + w.v_mat_2031) + w.v_mat_2040) + w.v_mat_2050) + w.v_mat_2060) ∧ ((((((w.v_mat_2026 + w.v_mat_2028) + w.v_mat_2030) + w.v_mat_2031) + w.v_mat_2040) + w.v_mat_2050) + w.v_mat_2060) ≤ (8500500000 / 1 : Rat)) := by
  rw [hr43]
#print axioms Bridges.bridge23
end Bridges
