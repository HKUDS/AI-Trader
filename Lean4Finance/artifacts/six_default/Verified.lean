import Init
namespace Fidelity
set_option maxRecDepth 4096
set_option maxHeartbeats 2000000
namespace alba
-- block 589 USDm
def v_capex26 : Rat := (-5551 / 1 : Rat)
-- block 620 USDm
def v_cash : Rat := (133748 / 1 : Rat)
-- block 626 USD
def v_dcfprice : Rat := (5367 / 50 : Rat)
-- block 582 USDm
def v_dep26 : Rat := (438 / 1 : Rat)
-- block 612 USDm
def v_disc26 : Rat := (99210 / 1 : Rat)
-- block 613 USDm
def v_disc27 : Rat := (117618 / 1 : Rat)
-- block 614 USDm
def v_disc28 : Rat := (136285 / 1 : Rat)
-- block 615 USDm
def v_disc29 : Rat := (142883 / 1 : Rat)
-- block 616 USDm
def v_disc30 : Rat := (143307 / 1 : Rat)
-- block 617 USDm
def v_disc31 : Rat := (142643 / 1 : Rat)
-- block 618 USDm
def v_discTV : Rat := (1746859 / 1 : Rat)
-- block 596 USDm
def v_dnwc26 : Rat := (-3615 / 1 : Rat)
-- block 267 USDm
def v_ebit25 : Rat := (81453 / 1 : Rat)
-- block 575 USDm
def v_ebitda26 : Rat := (107938 / 1 : Rat)
-- block 187 pct
def v_ebitmargin25 : Rat := (312 / 5 : Rat)
-- block 77 USD
def v_eps26d : Rat := (433 / 100 : Rat)
-- block 622 USDm
def v_ev : Rat := (2662552 / 1 : Rat)
-- block 603 USDm
def v_fcff26 : Rat := (99210 / 1 : Rat)
-- block 608 USDm
def v_fcff31 : Rat := (256959 / 1 : Rat)
-- block 199 pct
def v_g : Rat := (4 / 1 : Rat)
-- block 185 pct
def v_growth24 : Rat := (126 / 1 : Rat)
-- block 238 pct
def v_growth26 : Rat := (70 / 1 : Rat)
-- block 84 multiple
def v_pe26 : Rat := (164 / 5 : Rat)
-- block 630 multiple
def v_peMult : Rat := (50 / 1 : Rat)
-- block 632 USD
def v_peprice : Rat := (217 / 1 : Rat)
-- block 54 USD
def v_quote : Rat := (14197 / 100 : Rat)
-- block 242 USDm
def v_rev23 : Rat := (26974 / 1 : Rat)
-- block 242 USDm
def v_rev24 : Rat := (60922 / 1 : Rat)
-- block 242 USDm
def v_rev25 : Rat := (130497 / 1 : Rat)
-- block 242 USDm
def v_rev26 : Rat := (221410 / 1 : Rat)
-- block 624 sharesM
def v_shares : Rat := (24804 / 1 : Rat)
-- block 611 USDm
def v_sumdisc : Rat := (2528805 / 1 : Rat)
-- block 4 USD
def v_target : Rat := (178 / 1 : Rat)
-- block 609 USDm
def v_tv : Rat := (3146817 / 1 : Rat)
-- block 4 pct
def v_upside : Rat := (127 / 5 : Rat)
-- block 199 pct
def v_waccText : Rat := (25 / 2 : Rat)
theorem verify_t_dcf_per_share : (v_dcfprice - (1 / 200 : Rat) ≤ (v_ev / v_shares) ∧ (v_ev / v_shares) ≤ v_dcfprice + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_t_dcf_per_share
theorem verify_t_dcf_sum : ((((((v_disc26 + v_disc27) + v_disc28) + v_disc29) + v_disc30) + v_disc31) + v_discTV) = v_sumdisc := by decide +kernel
#print axioms verify_t_dcf_sum
theorem verify_t_ebit_margin_fy25 : (v_ebitmargin25 - (1 / 20 : Rat) ≤ ((v_ebit25 / v_rev25) * (100 / 1 : Rat)) ∧ ((v_ebit25 / v_rev25) * (100 / 1 : Rat)) ≤ v_ebitmargin25 + (1 / 20 : Rat)) := by decide +kernel
#print axioms verify_t_ebit_margin_fy25
theorem reject_t_ev_bridge : ¬ ((v_ev - (1 / 2 : Rat) ≤ (v_sumdisc + v_cash) ∧ (v_sumdisc + v_cash) ≤ v_ev + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_t_ev_bridge
theorem verify_t_fcff_bridge_fy26 : (((v_ebitda26 + v_dep26) + v_capex26) + v_dnwc26) = v_fcff26 := by decide +kernel
#print axioms verify_t_fcff_bridge_fy26
theorem verify_t_implied_pe_fy26 : (v_pe26 - (1 / 20 : Rat) ≤ (v_quote / v_eps26d) ∧ (v_quote / v_eps26d) ≤ v_pe26 + (1 / 20 : Rat)) := by decide +kernel
#print axioms verify_t_implied_pe_fy26
theorem verify_t_pe_price : (v_peprice - (1 / 2 : Rat) ≤ (v_peMult * v_eps26d) ∧ (v_peMult * v_eps26d) ≤ v_peprice + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_t_pe_price
theorem verify_t_rev_growth_fy24 : (v_growth24 - (1 / 2 : Rat) ≤ (((v_rev24 / v_rev23) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ∧ (((v_rev24 / v_rev23) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ≤ v_growth24 + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_t_rev_growth_fy24
theorem verify_t_rev_growth_fy26 : (v_growth26 - (1 / 2 : Rat) ≤ (((v_rev26 / v_rev25) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ∧ (((v_rev26 / v_rev25) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ≤ v_growth26 + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_t_rev_growth_fy26
theorem reject_t_terminal_value : ¬ ((v_tv - (1 / 2 : Rat) ≤ ((v_fcff31 * ((100 / 1 : Rat) + v_g)) / (v_waccText - v_g)) ∧ ((v_fcff31 * ((100 / 1 : Rat) + v_g)) / (v_waccText - v_g)) ≤ v_tv + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_t_terminal_value
theorem verify_t_upside : (v_upside - (1 / 20 : Rat) ≤ (((v_target / v_quote) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ∧ (((v_target / v_quote) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ≤ v_upside + (1 / 20 : Rat)) := by decide +kernel
#print axioms verify_t_upside
end alba
namespace henry
-- block 4910 USDm
def v_changeIC28 : Rat := (1972707 / 50 : Rat)
-- block 4403 USDm
def v_cogs25 : Rat := (32639 / 1 : Rat)
-- block 5099 USDm
def v_cvDCF : Rat := (6975759 / 1 : Rat)
-- block 5068 pct
def v_cvGrowth : Rat := (5 / 1 : Rat)
-- block 5070 pct
def v_cvROIC : Rat := (6027 / 25 : Rat)
-- block 5127 sharesM
def v_dcfShares : Rat := (24760 / 1 : Rat)
-- block 3113 USDm
def v_debt25 : Rat := (8463 / 1 : Rat)
-- block 2801 USD
def v_eps26 : Rat := (102 / 25 : Rat)
-- block 5125 USDm
def v_equityValue : Rat := (3690170 / 1 : Rat)
-- block 5832 USDm
def v_esop : Rat := (15736 / 1 : Rat)
-- block 5115 USDm
def v_excessCash : Rat := (1960 / 1 : Rat)
-- block 5088 USDm
def v_fcf26 : Rat := (74057 / 1 : Rat)
-- block 5090 USDm
def v_fcf28 : Rat := (227654 / 1 : Rat)
-- block 3839 pct
def v_gm25 : Rat := (7499 / 100 : Rat)
-- block 2119 pct
def v_growth26 : Rat := (8533 / 100 : Rat)
-- block 10 USD
def v_headlineTarget : Rat := (152 / 1 : Rat)
-- block 5133 USD
def v_impliedToday : Rat := (15227 / 100 : Rat)
-- block 5130 USD
def v_ivLastFYE : Rat := (3726 / 25 : Rat)
-- block 2787 USDm
def v_ni26 : Rat := (100373 / 1 : Rat)
-- block 4900 USDm
def v_noplat28 : Rat := (267108 / 1 : Rat)
-- block 4907 USDm
def v_noplat35 : Rat := (636479 / 1 : Rat)
-- block 5112 USDm
def v_opAssets : Rat := (3682032 / 1 : Rat)
-- block 2689 USDm
def v_opinc26 : Rat := (121308 / 1 : Rat)
-- block 3911 pct
def v_opmargin26 : Rat := (1254 / 25 : Rat)
-- block 3141 USDm
def v_otherLiab25 : Rat := (4245 / 1 : Rat)
-- block 5101 USDm
def v_pvfc26 : Rat := (64999 / 1 : Rat)
-- block 19 USD
def v_quoteCover : Rat := (101 / 1 : Rat)
-- block 4389 USDm
def v_rev25 : Rat := (130497 / 1 : Rat)
-- block 4390 USDm
def v_rev26 : Rat := (241854 / 1 : Rat)
-- block 5117 USDm
def v_securities : Rat := (34621 / 1 : Rat)
-- block 24 pct
def v_upsideCover : Rat := (50 / 1 : Rat)
-- block 5072 pct
def v_wacc : Rat := (1393 / 100 : Rat)
-- block 2829 sharesM
def v_wavgShares26 : Rat := (24619 / 1 : Rat)
theorem verify_cover_upside_audit : (v_upsideCover - (1 / 2 : Rat) ≤ (((v_headlineTarget / v_quoteCover) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ∧ (((v_headlineTarget / v_quoteCover) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ≤ v_upsideCover + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_cover_upside_audit
theorem verify_dcf_per_share_last_fye : (v_ivLastFYE - (1 / 200 : Rat) ≤ (v_equityValue / v_dcfShares) ∧ (v_equityValue / v_dcfShares) ≤ v_ivLastFYE + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_dcf_per_share_last_fye
theorem verify_eps_2026 : (v_eps26 - (1 / 200 : Rat) ≤ (v_ni26 / v_wavgShares26) ∧ (v_ni26 / v_wavgShares26) ≤ v_eps26 + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_eps_2026
theorem reject_equity_value_bridge : ¬ ((v_equityValue - (1 / 2 : Rat) ≤ (((((v_opAssets + v_excessCash) + v_securities) - v_debt25) - v_otherLiab25) - v_esop) ∧ (((((v_opAssets + v_excessCash) + v_securities) - v_debt25) - v_otherLiab25) - v_esop) ≤ v_equityValue + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_equity_value_bridge
theorem verify_fcf_2028 : (v_fcf28 - (1 / 2 : Rat) ≤ (v_noplat28 - v_changeIC28) ∧ (v_noplat28 - v_changeIC28) ≤ v_fcf28 + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_fcf_2028
theorem verify_gross_margin_2025 : (v_gm25 - (1 / 200 : Rat) ≤ (((v_rev25 - v_cogs25) / v_rev25) * (100 / 1 : Rat)) ∧ (((v_rev25 - v_cogs25) / v_rev25) * (100 / 1 : Rat)) ≤ v_gm25 + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_gross_margin_2025
theorem verify_operating_margin_2026 : (v_opmargin26 - (1 / 200 : Rat) ≤ ((v_opinc26 / v_rev26) * (100 / 1 : Rat)) ∧ ((v_opinc26 / v_rev26) * (100 / 1 : Rat)) ≤ v_opmargin26 + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_operating_margin_2026
theorem reject_pv_fcf_2026 : ¬ ((v_pvfc26 - (1 / 2 : Rat) ≤ (v_fcf26 / ((1 / 1 : Rat) + (v_wacc / (100 / 1 : Rat)))) ∧ (v_fcf26 / ((1 / 1 : Rat) + (v_wacc / (100 / 1 : Rat)))) ≤ v_pvfc26 + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_pv_fcf_2026
theorem verify_rev_growth_2026 : (v_growth26 - (1 / 200 : Rat) ≤ (((v_rev26 / v_rev25) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ∧ (((v_rev26 / v_rev25) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ≤ v_growth26 + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_rev_growth_2026
theorem verify_target_rounding : (v_headlineTarget - (1 / 2 : Rat) ≤ v_impliedToday ∧ v_impliedToday ≤ v_headlineTarget + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_target_rounding
theorem reject_terminal_value_dcf : ¬ ((v_cvDCF - (1 / 2 : Rat) ≤ ((v_noplat35 * ((1 / 1 : Rat) - (v_cvGrowth / v_cvROIC))) / ((v_wacc / (100 / 1 : Rat)) - (v_cvGrowth / (100 / 1 : Rat)))) ∧ ((v_noplat35 * ((1 / 1 : Rat) - (v_cvGrowth / v_cvROIC))) / ((v_wacc / (100 / 1 : Rat)) - (v_cvGrowth / (100 / 1 : Rat)))) ≤ v_cvDCF + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_terminal_value_dcf
end henry
namespace iowa
-- block 3090 ratio
def v_beta : Rat := (59 / 25 : Rat)
-- block 2234 USDm
def v_cash_beg26 : Rat := (8589 / 1 : Rat)
-- block 2244 USDm
def v_cash_end26 : Rat := (48579 / 1 : Rat)
-- block 1311 USDm
def v_cn25 : Rat := (116193 / 1 : Rat)
-- block 1312 USDm
def v_cn26 : Rat := (209147 / 1 : Rat)
-- block 1416 pct
def v_cn_g26 : Rat := (80 / 1 : Rat)
-- block 3167 USDm
def v_cv : Rat := (8439564 / 1 : Rat)
-- block 3138 pct
def v_cv_g : Rat := (5 / 1 : Rat)
-- block 3128 pct
def v_dw : Rat := (37 / 50 : Rat)
-- block 3190 USDm
def v_eqv : Rat := (4249310 / 1 : Rat)
-- block 3118 pct
def v_eqw : Rat := (4963 / 50 : Rat)
-- block 3093 pct
def v_erp : Rat := (19 / 4 : Rat)
-- block 3157 USDm
def v_fcf26 : Rat := (64117 / 1 : Rat)
-- block 3165 USDm
def v_fcf34 : Rat := (867877 / 1 : Rat)
-- block 3196 USD
def v_implied_px : Rat := (9911 / 50 : Rat)
-- block 3109 pct
def v_kd_at : Rat := (96 / 25 : Rat)
-- block 3096 pct
def v_ke : Rat := (761 / 50 : Rat)
-- block 2224 USDm
def v_netinc26 : Rat := (39990 / 1 : Rat)
-- block 1627 USDm
def v_ni24 : Rat := (29760 / 1 : Rat)
-- block 2582 pct
def v_npm24 : Rat := (977 / 20 : Rat)
-- block 3169 USDm
def v_pv_fcf26 : Rat := (55688 / 1 : Rat)
-- block 12 USD
def v_quote : Rat := (9109 / 50 : Rat)
-- block 1478 USDm
def v_rev24 : Rat := (60922 / 1 : Rat)
-- block 3087 pct
def v_rf : Rat := (201 / 50 : Rat)
-- block 3192 sharesM
def v_shares_dcf : Rat := (24231 / 1 : Rat)
-- block 15 USD
def v_target : Rat := (9911 / 50 : Rat)
-- block 1337 USDm
def v_tot25 : Rat := (130497 / 1 : Rat)
-- block 1338 USDm
def v_tot26 : Rat := (225597 / 1 : Rat)
-- block 1456 pct
def v_tot_g26 : Rat := (729 / 10 : Rat)
-- block 20 pct
def v_upside : Rat := (44 / 5 : Rat)
-- block 3133 pct
def v_wacc : Rat := (757 / 50 : Rat)
theorem reject_capm_cost_of_equity : ¬ ((v_ke - (1 / 200 : Rat) ≤ (v_rf + (v_beta * v_erp)) ∧ (v_rf + (v_beta * v_erp)) ≤ v_ke + (1 / 200 : Rat))) := by decide +kernel
#print axioms reject_capm_cost_of_equity
theorem verify_cf_rollforward_2026e : (v_cash_beg26 + v_netinc26) = v_cash_end26 := by decide +kernel
#print axioms verify_cf_rollforward_2026e
theorem verify_cn_growth_2026e : (v_cn_g26 - (1 / 20 : Rat) ≤ (((v_cn26 / v_cn25) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ∧ (((v_cn26 / v_cn25) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ≤ v_cn_g26 + (1 / 20 : Rat)) := by decide +kernel
#print axioms verify_cn_growth_2026e
theorem reject_dcf_cv_gordon : ¬ ((v_cv - (1 / 2 : Rat) ≤ (((v_fcf34 * ((100 / 1 : Rat) + v_cv_g)) / (100 / 1 : Rat)) / ((v_wacc - v_cv_g) / (100 / 1 : Rat))) ∧ (((v_fcf34 * ((100 / 1 : Rat) + v_cv_g)) / (100 / 1 : Rat)) / ((v_wacc - v_cv_g) / (100 / 1 : Rat))) ≤ v_cv + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_dcf_cv_gordon
theorem reject_dcf_per_share_vs_implied : ¬ ((v_implied_px - (1 / 200 : Rat) ≤ (v_eqv / v_shares_dcf) ∧ (v_eqv / v_shares_dcf) ≤ v_implied_px + (1 / 200 : Rat))) := by decide +kernel
#print axioms reject_dcf_per_share_vs_implied
theorem reject_dcf_pv_2026_discount : ¬ ((v_pv_fcf26 - (1 / 2 : Rat) ≤ ((v_fcf26 * (100 / 1 : Rat)) / ((100 / 1 : Rat) + v_wacc)) ∧ ((v_fcf26 * (100 / 1 : Rat)) / ((100 / 1 : Rat) + v_wacc)) ≤ v_pv_fcf26 + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_dcf_pv_2026_discount
theorem verify_net_margin_2024 : (v_npm24 - (1 / 200 : Rat) ≤ ((v_ni24 / v_rev24) * (100 / 1 : Rat)) ∧ ((v_ni24 / v_rev24) * (100 / 1 : Rat)) ≤ v_npm24 + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_net_margin_2024
theorem verify_total_rev_growth_2026e : (v_tot_g26 - (1 / 20 : Rat) ≤ (((v_tot26 / v_tot25) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ∧ (((v_tot26 / v_tot25) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ≤ v_tot_g26 + (1 / 20 : Rat)) := by decide +kernel
#print axioms verify_total_rev_growth_2026e
theorem verify_upside_vs_prices : (v_upside - (1 / 20 : Rat) ≤ (((v_target / v_quote) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ∧ (((v_target / v_quote) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ≤ v_upside + (1 / 20 : Rat)) := by decide +kernel
#print axioms verify_upside_vs_prices
theorem verify_wacc_from_weights : (v_wacc - (1 / 200 : Rat) ≤ (((v_ke * v_eqw) / (100 / 1 : Rat)) + ((v_kd_at * v_dw) / (100 / 1 : Rat))) ∧ (((v_ke * v_eqw) / (100 / 1 : Rat)) + ((v_kd_at * v_dw) / (100 / 1 : Rat))) ≤ v_wacc + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_wacc_from_weights
end iowa
namespace sigma
-- block 3701 USDm
def v_cfo25 : Rat := (64089 / 1 : Rat)
-- block 3702 USDm
def v_cfo26 : Rat := (77420 / 1 : Rat)
-- block 3678 USDm
def v_cfop25 : Rat := (72880 / 1 : Rat)
-- block 3279 USDm
def v_cogs26 : Rat := (-47833 / 1 : Rat)
-- block 3324 USDm
def v_ebit26 : Rat := (134636 / 1 : Rat)
-- block 3383 USD
def v_epsfd26 : Rat := (469 / 100 : Rat)
-- block 3911 pct
def v_epsgrowth26 : Rat := (60 / 1 : Rat)
-- block 3772 USDm
def v_fcf26 : Rat := (151407 / 1 : Rat)
-- block 3417 sharesM
def v_fdshares26 : Rat := (24420 / 1 : Rat)
-- block 3836 USD
def v_iv26 : Rat := (223 / 1 : Rat)
-- block 3764 USDm
def v_netcf26 : Rat := (14420 / 1 : Rat)
-- block 3365 USDm
def v_netprofit26 : Rat := (114477 / 1 : Rat)
-- block 3693 USDm
def v_others25 : Rat := (1813 / 1 : Rat)
-- block 3826 multiple
def v_pe26 : Rat := (307 / 10 : Rat)
-- block 4 USD
def v_price : Rat := (2877 / 20 : Rat)
-- block 3297 USDm
def v_rd26 : Rat := (-25500 / 1 : Rat)
-- block 3269 USDm
def v_rev24 : Rat := (60920 / 1 : Rat)
-- block 3270 USDm
def v_rev25 : Rat := (130500 / 1 : Rat)
-- block 3271 USDm
def v_rev26 : Rat := (212500 / 1 : Rat)
-- block 3274 pct
def v_revGrowth25 : Rat := (114 / 1 : Rat)
-- block 3275 pct
def v_revGrowth26 : Rat := (63 / 1 : Rat)
-- block 3846 pct
def v_rule95_26 : Rat := (126 / 1 : Rat)
-- block 3288 USDm
def v_sga26 : Rat := (-4531 / 1 : Rat)
-- block 3833 ratio
def v_targetpeg26 : Rat := (4 / 5 : Rat)
-- block 539 pct
def v_upside55 : Rat := (55 / 1 : Rat)
-- block 3686 USDm
def v_wc25 : Rat := (-10604 / 1 : Rat)
theorem verify_cfo_bridge_fy25 : ((v_cfop25 + v_wc25) + v_others25) = v_cfo25 := by decide +kernel
#print axioms verify_cfo_bridge_fy25
theorem verify_ebit_bridge_fy26f : (((v_rev26 + v_cogs26) + v_sga26) + v_rd26) = v_ebit26 := by decide +kernel
#print axioms verify_ebit_bridge_fy26f
theorem verify_eps_fd_fy26f : (v_epsfd26 - (1 / 200 : Rat) ≤ (v_netprofit26 / v_fdshares26) ∧ (v_netprofit26 / v_fdshares26) ≤ v_epsfd26 + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_eps_fd_fy26f
theorem verify_pe_fy26f : (v_pe26 - (1 / 20 : Rat) ≤ (v_price / v_epsfd26) ∧ (v_price / v_epsfd26) ≤ v_pe26 + (1 / 20 : Rat)) := by decide +kernel
#print axioms verify_pe_fy26f
theorem verify_rev_growth_fy25 : (v_revGrowth25 - (1 / 2 : Rat) ≤ (((v_rev25 / v_rev24) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ∧ (((v_rev25 / v_rev24) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ≤ v_revGrowth25 + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_rev_growth_fy25
theorem verify_rev_growth_fy26f : (v_revGrowth26 - (1 / 2 : Rat) ≤ (((v_rev26 / v_rev25) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ∧ (((v_rev26 / v_rev25) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ≤ v_revGrowth26 + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_rev_growth_fy26f
theorem verify_rule95_fy26f : (v_rule95_26 - (1 / 2 : Rat) ≤ ((((v_rev26 / v_rev25) - (1 / 1 : Rat)) * (100 / 1 : Rat)) + ((v_ebit26 / v_rev26) * (100 / 1 : Rat))) ∧ ((((v_rev26 / v_rev25) - (1 / 1 : Rat)) * (100 / 1 : Rat)) + ((v_ebit26 / v_rev26) * (100 / 1 : Rat))) ≤ v_rule95_26 + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_rule95_fy26f
theorem verify_upside_audit_223 : (v_upside55 - (1 / 2 : Rat) ≤ (((v_iv26 / v_price) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ∧ (((v_iv26 / v_price) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ≤ v_upside55 + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_upside_audit_223
end sigma
end Fidelity
