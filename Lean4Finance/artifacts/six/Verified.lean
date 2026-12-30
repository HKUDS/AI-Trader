import Init
namespace Fidelity
set_option maxRecDepth 4096
set_option maxHeartbeats 2000000
namespace alba
-- block 491 USDm
def v_cfo26 : Rat := (106916 / 1 : Rat)
-- block 620 USDm
def v_dcfCash : Rat := (133748 / 1 : Rat)
-- block 611 USDm
def v_dcfCore : Rat := (2528805 / 1 : Rat)
-- block 622 USDm
def v_dcfEv : Rat := (2662552 / 1 : Rat)
-- block 626 USD
def v_dcfPrice : Rat := (5367 / 50 : Rat)
-- block 267 USDm
def v_ebit26 : Rat := (122883 / 1 : Rat)
-- block 126 pct
def v_ebitFloor : Rat := (55 / 1 : Rat)
-- block 77 USD
def v_eps26 : Rat := (433 / 100 : Rat)
-- block 29 USDbn
def v_fcfFloor : Rat := (30 / 1 : Rat)
-- block 608 USDm
def v_fcff2031 : Rat := (256959 / 1 : Rat)
-- block 119 pct
def v_grossFloor : Rat := (60 / 1 : Rat)
-- block 248 USDm
def v_grossProfit26 : Rat := (141703 / 1 : Rat)
-- block 80 pct
def v_growth70 : Rat := (70 / 1 : Rat)
-- block 630 multiple
def v_peMultiple : Rat := (50 / 1 : Rat)
-- block 632 USD
def v_pePrice : Rat := (217 / 1 : Rat)
-- block 4 USD
def v_priceTarget : Rat := (178 / 1 : Rat)
-- block 4 pct
def v_printedUpside : Rat := (127 / 5 : Rat)
-- block 54 USD
def v_referencePrice : Rat := (14197 / 100 : Rat)
-- block 242 USDm
def v_revenue24 : Rat := (60922 / 1 : Rat)
-- block 242 USDm
def v_revenue25 : Rat := (130497 / 1 : Rat)
-- block 242 USDm
def v_revenue26 : Rat := (221410 / 1 : Rat)
-- block 624 sharesM
def v_sharesOutstanding : Rat := (24804 / 1 : Rat)
-- block 199 pct
def v_terminalGrowth : Rat := (4 / 1 : Rat)
-- block 609 USDm
def v_terminalValue : Rat := (3146817 / 1 : Rat)
-- block 199 pct
def v_waccNarrative : Rat := (25 / 2 : Rat)
-- block 628 pct
def v_waccTable : Rat := (13 / 1 : Rat)
theorem reject_dcfEvBridge : ¬ ((v_dcfEv - (1 / 2 : Rat) ≤ (v_dcfCore + v_dcfCash) ∧ (v_dcfCore + v_dcfCash) ≤ v_dcfEv + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_dcfEvBridge
theorem verify_dcfPerShare : (v_dcfPrice - (1 / 200 : Rat) ≤ (v_dcfEv / v_sharesOutstanding) ∧ (v_dcfEv / v_sharesOutstanding) ≤ v_dcfPrice + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_dcfPerShare
theorem verify_ebitMargin26 : ((v_ebit26 / v_revenue26) * (100 / 1 : Rat)) > v_ebitFloor := by decide +kernel
#print axioms verify_ebitMargin26
theorem verify_grossMargin26 : ((v_grossProfit26 / v_revenue26) * (100 / 1 : Rat)) > v_grossFloor := by decide +kernel
#print axioms verify_grossMargin26
theorem reject_growth25 : ¬ ((v_growth70 - (1 / 2 : Rat) ≤ (((v_revenue25 / v_revenue24) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ∧ (((v_revenue25 / v_revenue24) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ≤ v_growth70 + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_growth25
theorem verify_growth26 : (v_growth70 - (1 / 2 : Rat) ≤ (((v_revenue26 / v_revenue25) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ∧ (((v_revenue26 / v_revenue25) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ≤ v_growth70 + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_growth26
theorem verify_peBridge : (v_pePrice - (1 / 2 : Rat) ≤ (v_eps26 * v_peMultiple) ∧ (v_eps26 * v_peMultiple) ≤ v_pePrice + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_peBridge
theorem verify_targetUpside : (v_printedUpside - (1 / 20 : Rat) ≤ (((v_priceTarget / v_referencePrice) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ∧ (((v_priceTarget / v_referencePrice) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ≤ v_printedUpside + (1 / 20 : Rat)) := by decide +kernel
#print axioms verify_targetUpside
theorem reject_terminalValueMechanics : ¬ ((v_terminalValue - (1 / 2 : Rat) ≤ ((v_fcff2031 * ((1 / 1 : Rat) + (v_terminalGrowth / (100 / 1 : Rat)))) / ((v_waccTable - v_terminalGrowth) / (100 / 1 : Rat))) ∧ ((v_fcff2031 * ((1 / 1 : Rat) + (v_terminalGrowth / (100 / 1 : Rat)))) / ((v_waccTable - v_terminalGrowth) / (100 / 1 : Rat))) ≤ v_terminalValue + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_terminalValueMechanics
theorem reject_waccConsistency : ¬ (v_waccNarrative = v_waccTable) := by decide +kernel
#print axioms reject_waccConsistency
end alba
namespace henry
-- block 4957 USDm
def v_beginIC35 : Rat := (264012 / 1 : Rat)
-- block 4914 USDm
def v_changeIC35 : Rat := (697099 / 100 : Rat)
-- block 3784 pct
def v_cogs26 : Rat := (2909 / 100 : Rat)
-- block 5025 pct
def v_costEquity : Rat := (1397 / 100 : Rat)
-- block 5044 USD
def v_currentQuote : Rat := (10149 / 100 : Rat)
-- block 3798 pct
def v_da26Pct : Rat := (9 / 10 : Rat)
-- block 5133 USD
def v_dcfPrice : Rat := (15227 / 100 : Rat)
-- block 5127 sharesM
def v_dcfShares : Rat := (24760 / 1 : Rat)
-- block 1630 USD
def v_ddmPrice : Rat := (4517 / 50 : Rat)
-- block 5125 USDm
def v_equityValue : Rat := (3690170 / 1 : Rat)
-- block 5097 USDm
def v_fcf35 : Rat := (629508 / 1 : Rat)
-- block 2627 USDm
def v_gp35 : Rat := (897449 / 1 : Rat)
-- block 3840 pct
def v_gross26 : Rat := (7001 / 100 : Rat)
-- block 3849 pct
def v_gross35 : Rat := (8391 / 100 : Rat)
-- block 5130 USD
def v_intrinsicLastFYE : Rat := (3726 / 25 : Rat)
-- block 5058 pct
def v_mvDebtWeight : Rat := (2 / 5 : Rat)
-- block 5047 pct
def v_mvEquityWeight : Rat := (498 / 5 : Rat)
-- block 4009 pct
def v_netMargin26 : Rat := (83 / 2 : Rat)
-- block 2787 USDm
def v_ni26 : Rat := (100373 / 1 : Rat)
-- block 4907 USDm
def v_nopat35 : Rat := (636479 / 1 : Rat)
-- block 5034 pct
def v_preTaxDebtCost : Rat := (511 / 100 : Rat)
-- block 24 pct
def v_publishedUpside : Rat := (50 / 1 : Rat)
-- block 2549 USDm
def v_rev25 : Rat := (130497 / 1 : Rat)
-- block 2550 USDm
def v_rev26 : Rat := (241854 / 1 : Rat)
-- block 2551 USDm
def v_rev27 : Rat := (384833 / 1 : Rat)
-- block 2557 USDm
def v_rev35 : Rat := (1069561 / 1 : Rat)
-- block 2119 pct
def v_revGrowth26 : Rat := (8533 / 100 : Rat)
-- block 2120 pct
def v_revGrowth27 : Rat := (1478 / 25 : Rat)
-- block 4969 pct
def v_roic35 : Rat := (6027 / 25 : Rat)
-- block 10 USD
def v_targetPrice : Rat := (152 / 1 : Rat)
-- block 5072 pct
def v_wacc : Rat := (1393 / 100 : Rat)
theorem verify_dcf_over_ddm : v_dcfPrice > v_ddmPrice := by decide +kernel
#print axioms verify_dcf_over_ddm
theorem verify_equity_per_share : (v_intrinsicLastFYE - (1 / 200 : Rat) ≤ (v_equityValue / v_dcfShares) ∧ (v_equityValue / v_dcfShares) ≤ v_intrinsicLastFYE + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_equity_per_share
theorem verify_fcf_2035 : (v_fcf35 - (1 / 2 : Rat) ≤ (v_nopat35 - v_changeIC35) ∧ (v_nopat35 - v_changeIC35) ≤ v_fcf35 + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_fcf_2035
theorem verify_gross_margin_2026 : (v_gross26 - (1 / 200 : Rat) ≤ (((100 / 1 : Rat) - v_cogs26) - v_da26Pct) ∧ (((100 / 1 : Rat) - v_cogs26) - v_da26Pct) ≤ v_gross26 + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_gross_margin_2026
theorem verify_gross_margin_2035 : (v_gross35 - (1 / 200 : Rat) ≤ ((v_gp35 / v_rev35) * (100 / 1 : Rat)) ∧ ((v_gp35 / v_rev35) * (100 / 1 : Rat)) ≤ v_gross35 + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_gross_margin_2035
theorem verify_net_margin_2026 : (v_netMargin26 - (1 / 200 : Rat) ≤ ((v_ni26 / v_rev26) * (100 / 1 : Rat)) ∧ ((v_ni26 / v_rev26) * (100 / 1 : Rat)) ≤ v_netMargin26 + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_net_margin_2026
theorem verify_published_upside : (v_publishedUpside - (1 / 2 : Rat) ≤ (((v_targetPrice - v_currentQuote) / v_currentQuote) * (100 / 1 : Rat)) ∧ (((v_targetPrice - v_currentQuote) / v_currentQuote) * (100 / 1 : Rat)) ≤ v_publishedUpside + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_published_upside
theorem verify_rev26_growth : (v_revGrowth26 - (1 / 200 : Rat) ≤ (((v_rev26 - v_rev25) / v_rev25) * (100 / 1 : Rat)) ∧ (((v_rev26 - v_rev25) / v_rev25) * (100 / 1 : Rat)) ≤ v_revGrowth26 + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_rev26_growth
theorem verify_rev27_growth : (v_revGrowth27 - (1 / 200 : Rat) ≤ (((v_rev27 - v_rev26) / v_rev26) * (100 / 1 : Rat)) ∧ (((v_rev27 - v_rev26) / v_rev26) * (100 / 1 : Rat)) ≤ v_revGrowth27 + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_rev27_growth
theorem verify_terminal_roic : (v_roic35 - (1 / 200 : Rat) ≤ ((v_nopat35 / v_beginIC35) * (100 / 1 : Rat)) ∧ ((v_nopat35 / v_beginIC35) * (100 / 1 : Rat)) ≤ v_roic35 + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_terminal_roic
theorem verify_wacc_build : (v_wacc - (1 / 200 : Rat) ≤ (((v_costEquity * v_mvEquityWeight) / (100 / 1 : Rat)) + ((v_preTaxDebtCost * v_mvDebtWeight) / (100 / 1 : Rat))) ∧ (((v_costEquity * v_mvEquityWeight) / (100 / 1 : Rat)) + ((v_preTaxDebtCost * v_mvDebtWeight) / (100 / 1 : Rat))) ≤ v_wacc + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_wacc_build
end henry
namespace iowa
-- block 3109 pct
def v_aftertax_cod : Rat := (96 / 25 : Rat)
-- block 3090 ratio
def v_beta : Rat := (59 / 25 : Rat)
-- block 1311 USDm
def v_cn_2025 : Rat := (116193 / 1 : Rat)
-- block 1312 USDm
def v_cn_2026e : Rat := (209147 / 1 : Rat)
-- block 1416 pct
def v_cn_growth_2026e : Rat := (80 / 1 : Rat)
-- block 3096 pct
def v_coe : Rat := (761 / 50 : Rat)
-- block 3157 USDm
def v_dcf_fcf_2026e : Rat := (64117 / 1 : Rat)
-- block 3186 USDm
def v_debt_dcf : Rat := (-27031 / 1 : Rat)
-- block 3190 USDm
def v_equity_value : Rat := (4249310 / 1 : Rat)
-- block 3093 pct
def v_erp : Rat := (19 / 4 : Rat)
-- block 3182 USDm
def v_excess_cash : Rat := (37120 / 1 : Rat)
-- block 1327 USDm
def v_gfx_2026e : Rat := (16450 / 1 : Rat)
-- block 3196 USD
def v_implied_today : Rat := (9911 / 50 : Rat)
-- block 3194 USD
def v_intrinsic_fye : Rat := (175 / 1 : Rat)
-- block 3184 USDm
def v_mkt_sec : Rat := (35888 / 1 : Rat)
-- block 3117 USDm
def v_mv_equity : Rat := (4538770 / 1 : Rat)
-- block 2102 USDm
def v_ocf_2026e : Rat := (71998 / 1 : Rat)
-- block 2123 USDm
def v_ppe_change_2026e : Rat := (-2296 / 1 : Rat)
-- block 3115 USD
def v_price_wacc : Rat := (18543 / 100 : Rat)
-- block 3188 USDm
def v_pv_leases_dcf : Rat := (-1704 / 1 : Rat)
-- block 12 USD
def v_quote_price : Rat := (9109 / 50 : Rat)
-- block 1478 USDm
def v_rev_2024 : Rat := (60922 / 1 : Rat)
-- block 1337 USDm
def v_rev_2025 : Rat := (130497 / 1 : Rat)
-- block 1338 USDm
def v_rev_2026e : Rat := (225597 / 1 : Rat)
-- block 3087 pct
def v_rf : Rat := (201 / 50 : Rat)
-- block 3192 sharesM
def v_shares_dcf : Rat := (24231 / 1 : Rat)
-- block 3113 sharesM
def v_shares_wacc : Rat := (24477 / 1 : Rat)
-- block 15 USD
def v_target_price : Rat := (9911 / 50 : Rat)
-- block 1455 pct
def v_total_growth_2025 : Rat := (571 / 5 : Rat)
-- block 20 pct
def v_upside_printed : Rat := (44 / 5 : Rat)
-- block 3179 USDm
def v_voa : Rat := (4205037 / 1 : Rat)
-- block 3128 pct
def v_w_debt : Rat := (37 / 50 : Rat)
-- block 3118 pct
def v_w_equity : Rat := (4963 / 50 : Rat)
-- block 3133 pct
def v_wacc : Rat := (757 / 50 : Rat)
theorem verify_t_capm_cost_of_equity : (v_rf + (v_beta * v_erp)) > v_coe := by decide +kernel
#print axioms verify_t_capm_cost_of_equity
theorem verify_t_cn_growth_2026e : (v_cn_growth_2026e - (1 / 20 : Rat) ≤ (((v_cn_2026e / v_cn_2025) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ∧ (((v_cn_2026e / v_cn_2025) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ≤ v_cn_growth_2026e + (1 / 20 : Rat)) := by decide +kernel
#print axioms verify_t_cn_growth_2026e
theorem verify_t_equity_bridge : ((((v_voa + v_excess_cash) + v_mkt_sec) + v_debt_dcf) + v_pv_leases_dcf) = v_equity_value := by decide +kernel
#print axioms verify_t_equity_bridge
theorem verify_t_fcf_2026e_bridge : (v_ocf_2026e + v_ppe_change_2026e) > v_dcf_fcf_2026e := by decide +kernel
#print axioms verify_t_fcf_2026e_bridge
theorem verify_t_implied_equals_target : v_implied_today = v_target_price := by decide +kernel
#print axioms verify_t_implied_equals_target
theorem verify_t_mv_equity : (v_mv_equity - (1 / 2 : Rat) ≤ (v_shares_wacc * v_price_wacc) ∧ (v_shares_wacc * v_price_wacc) ≤ v_mv_equity + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_t_mv_equity
theorem verify_t_per_share_value : (v_intrinsic_fye - (1 / 2 : Rat) ≤ (v_equity_value / v_shares_dcf) ∧ (v_equity_value / v_shares_dcf) ≤ v_intrinsic_fye + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_t_per_share_value
theorem verify_t_rev_growth_2025 : (v_total_growth_2025 - (1 / 20 : Rat) ≤ (((v_rev_2025 / v_rev_2024) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ∧ (((v_rev_2025 / v_rev_2024) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ≤ v_total_growth_2025 + (1 / 20 : Rat)) := by decide +kernel
#print axioms verify_t_rev_growth_2025
theorem verify_t_segment_sum_2026e : (v_cn_2026e + v_gfx_2026e) = v_rev_2026e := by decide +kernel
#print axioms verify_t_segment_sum_2026e
theorem verify_t_upside_cover : (v_upside_printed - (1 / 20 : Rat) ≤ (((v_target_price - v_quote_price) / v_quote_price) * (100 / 1 : Rat)) ∧ (((v_target_price - v_quote_price) / v_quote_price) * (100 / 1 : Rat)) ≤ v_upside_printed + (1 / 20 : Rat)) := by decide +kernel
#print axioms verify_t_upside_cover
theorem verify_t_wacc_from_weights : (v_wacc - (1 / 200 : Rat) ≤ (((v_w_equity / (100 / 1 : Rat)) * v_coe) + ((v_w_debt / (100 / 1 : Rat)) * v_aftertax_cod)) ∧ (((v_w_equity / (100 / 1 : Rat)) * v_coe) + ((v_w_debt / (100 / 1 : Rat)) * v_aftertax_cod)) ≤ v_wacc + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_t_wacc_from_weights
end iowa
namespace sigma
-- block 3702 USDm
def v_cfo26 : Rat := (77420 / 1 : Rat)
-- block 447 USDm
def v_ebit26 : Rat := (134636 / 1 : Rat)
-- block 386 pct
def v_ebitMargin26 : Rat := (63 / 1 : Rat)
-- block 3383 USD
def v_epsFD26 : Rat := (469 / 100 : Rat)
-- block 3384 USD
def v_epsFD27 : Rat := (13 / 2 : Rat)
-- block 3387 pct
def v_epsGrowth26 : Rat := (60 / 1 : Rat)
-- block 3388 pct
def v_epsGrowth27 : Rat := (39 / 1 : Rat)
-- block 3779 USD
def v_fcfPerShare26 : Rat := (31 / 5 : Rat)
-- block 3772 USDm
def v_freeCF26 : Rat := (151407 / 1 : Rat)
-- block 3836 USD
def v_intrinsic26 : Rat := (223 / 1 : Rat)
-- block 3837 USD
def v_intrinsic27 : Rat := (251 / 1 : Rat)
-- block 3764 USDm
def v_netCF26 : Rat := (14420 / 1 : Rat)
-- block 486 USDm
def v_ni26 : Rat := (114477 / 1 : Rat)
-- block 3826 multiple
def v_pe26 : Rat := (307 / 10 : Rat)
-- block 3970 multiple
def v_pegCurrent26 : Rat := (13 / 25 : Rat)
-- block 157 USD
def v_price : Rat := (2877 / 20 : Rat)
-- block 3270 USDm
def v_rev25 : Rat := (130500 / 1 : Rat)
-- block 403 USDm
def v_rev26 : Rat := (212500 / 1 : Rat)
-- block 3275 pct
def v_revGrowth26 : Rat := (63 / 1 : Rat)
-- block 3846 pct
def v_rule95_26 : Rat := (126 / 1 : Rat)
-- block 3417 sharesM
def v_sharesFD26 : Rat := (24420 / 1 : Rat)
-- block 3833 multiple
def v_targetPeg26 : Rat := (4 / 5 : Rat)
-- block 3834 multiple
def v_targetPeg27 : Rat := (1 / 1 : Rat)
-- block 5 pct
def v_upside52 : Rat := (52 / 1 : Rat)
-- block 539 pct
def v_upside55 : Rat := (55 / 1 : Rat)
theorem verify_ebitMargin26 : (v_ebitMargin26 - (1 / 2 : Rat) ≤ ((v_ebit26 / v_rev26) * (100 / 1 : Rat)) ∧ ((v_ebit26 / v_rev26) * (100 / 1 : Rat)) ≤ v_ebitMargin26 + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_ebitMargin26
theorem verify_epsFD26 : (v_epsFD26 - (1 / 200 : Rat) ≤ (v_ni26 / v_sharesFD26) ∧ (v_ni26 / v_sharesFD26) ≤ v_epsFD26 + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_epsFD26
theorem verify_fcfPerShare26 : (v_fcfPerShare26 - (1 / 20 : Rat) ≤ (v_freeCF26 / v_sharesFD26) ∧ (v_freeCF26 / v_sharesFD26) ≤ v_fcfPerShare26 + (1 / 20 : Rat)) := by decide +kernel
#print axioms verify_fcfPerShare26
theorem verify_pe26 : (v_pe26 - (1 / 20 : Rat) ≤ (v_price / v_epsFD26) ∧ (v_price / v_epsFD26) ≤ v_pe26 + (1 / 20 : Rat)) := by decide +kernel
#print axioms verify_pe26
theorem reject_pegCurrent26 : ¬ ((v_pegCurrent26 - (1 / 200 : Rat) ≤ (v_pe26 / (v_epsGrowth26 / (100 / 1 : Rat))) ∧ (v_pe26 / (v_epsGrowth26 / (100 / 1 : Rat))) ≤ v_pegCurrent26 + (1 / 200 : Rat))) := by decide +kernel
#print axioms reject_pegCurrent26
theorem verify_revGrowth26 : (v_revGrowth26 - (1 / 2 : Rat) ≤ (((v_rev26 - v_rev25) / v_rev25) * (100 / 1 : Rat)) ∧ (((v_rev26 - v_rev25) / v_rev25) * (100 / 1 : Rat)) ≤ v_revGrowth26 + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_revGrowth26
theorem verify_rule95_26 : (v_revGrowth26 + v_ebitMargin26) = v_rule95_26 := by decide +kernel
#print axioms verify_rule95_26
theorem reject_targetRoute26 : ¬ ((v_intrinsic26 - (1 / 2 : Rat) ≤ (((v_targetPeg26 * v_epsFD26) * v_epsGrowth26) / (100 / 1 : Rat)) ∧ (((v_targetPeg26 * v_epsFD26) * v_epsGrowth26) / (100 / 1 : Rat)) ≤ v_intrinsic26 + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_targetRoute26
theorem reject_targetRoute27 : ¬ ((v_intrinsic27 - (1 / 2 : Rat) ≤ (((v_targetPeg27 * v_epsFD27) * v_epsGrowth27) / (100 / 1 : Rat)) ∧ (((v_targetPeg27 * v_epsFD27) * v_epsGrowth27) / (100 / 1 : Rat)) ≤ v_intrinsic27 + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_targetRoute27
theorem verify_upside55 : (v_upside55 - (1 / 2 : Rat) ≤ (((v_intrinsic26 - v_price) / v_price) * (100 / 1 : Rat)) ∧ (((v_intrinsic26 - v_price) / v_price) * (100 / 1 : Rat)) ≤ v_upside55 + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_upside55
end sigma
end Fidelity
