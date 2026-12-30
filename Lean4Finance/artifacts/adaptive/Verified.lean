import Init
namespace Fidelity
set_option maxRecDepth 4096
set_option maxHeartbeats 2000000
namespace alba
-- block 326 USDm
def v_bsCash2025A : Rat := (140162 / 1 : Rat)
-- block 589 USDm
def v_capex2026E : Rat := (-5551 / 1 : Rat)
-- block 496 USDm
def v_cfCapex2026E : Rat := (-5551 / 1 : Rat)
-- block 545 USDm
def v_cff2026E : Rat := (-4413 / 1 : Rat)
-- block 511 USDm
def v_cfi2026E : Rat := (-5551 / 1 : Rat)
-- block 491 USDm
def v_cfo2026E : Rat := (106916 / 1 : Rat)
-- block 478 USDm
def v_da2026E : Rat := (3066 / 1 : Rat)
-- block 620 USDm
def v_dcfCash : Rat := (133748 / 1 : Rat)
-- block 626 USD
def v_dcfPrice : Rat := (5367 / 50 : Rat)
-- block 582 USDm
def v_dep2026E : Rat := (438 / 1 : Rat)
-- block 613 USDm
def v_disc2027E : Rat := (117618 / 1 : Rat)
-- block 611 USDm
def v_discTotal : Rat := (2528805 / 1 : Rat)
-- block 596 USDm
def v_dnwc2026E : Rat := (-3615 / 1 : Rat)
-- block 485 USDm
def v_dnwcCF2026E : Rat := (-3615 / 1 : Rat)
-- block 267 USDm
def v_ebit2025A : Rat := (81453 / 1 : Rat)
-- block 267 USDm
def v_ebit2026E : Rat := (122883 / 1 : Rat)
-- block 126 pct
def v_ebitFloor : Rat := (55 / 1 : Rat)
-- block 575 USDm
def v_ebitda2026E : Rat := (107938 / 1 : Rat)
-- block 77 USD
def v_eps2026E : Rat := (433 / 100 : Rat)
-- block 622 USDm
def v_ev : Rat := (2662552 / 1 : Rat)
-- block 603 USDm
def v_fcff2026E : Rat := (99210 / 1 : Rat)
-- block 604 USDm
def v_fcff2027E : Rat := (132311 / 1 : Rat)
-- block 608 USDm
def v_fcff2031E : Rat := (256959 / 1 : Rat)
-- block 185 pct
def v_g126FY24 : Rat := (126 / 1 : Rat)
-- block 186 pct
def v_g70FY25 : Rat := (70 / 1 : Rat)
-- block 80 pct
def v_g70FY26 : Rat := (70 / 1 : Rat)
-- block 193 pct
def v_gmFloor : Rat := (60 / 1 : Rat)
-- block 248 USDm
def v_gp2026E : Rat := (141703 / 1 : Rat)
-- block 417 USDm
def v_ltDebt2025A : Rat := (6414 / 1 : Rat)
-- block 194 USDbn
def v_netCashClaim : Rat := (35 / 1 : Rat)
-- block 558 USDm
def v_netChg2026E : Rat := (96952 / 1 : Rat)
-- block 313 USDm
def v_ni2026E : Rat := (107465 / 1 : Rat)
-- block 187 pct
def v_om2025Claim : Rat := (312 / 5 : Rat)
-- block 630 multiple
def v_pe : Rat := (50 / 1 : Rat)
-- block 84 multiple
def v_pe2026E : Rat := (164 / 5 : Rat)
-- block 632 USD
def v_pePrice : Rat := (217 / 1 : Rat)
-- block 4 USD
def v_pt : Rat := (178 / 1 : Rat)
-- block 54 USD
def v_quote : Rat := (14197 / 100 : Rat)
-- block 242 USDm
def v_rev2023A : Rat := (26974 / 1 : Rat)
-- block 242 USDm
def v_rev2024A : Rat := (60922 / 1 : Rat)
-- block 242 USDm
def v_rev2025A : Rat := (130497 / 1 : Rat)
-- block 242 USDm
def v_rev2026E : Rat := (221410 / 1 : Rat)
-- block 261 USDm
def v_sga2026E : Rat := (-4428 / 1 : Rat)
-- block 624 sharesM
def v_shares : Rat := (24804 / 1 : Rat)
-- block 199 pct
def v_tg : Rat := (4 / 1 : Rat)
-- block 609 USDm
def v_tv : Rat := (3146817 / 1 : Rat)
-- block 4 pct
def v_upside : Rat := (127 / 5 : Rat)
-- block 628 pct
def v_waccTable : Rat := (13 / 1 : Rat)
-- block 199 pct
def v_waccText : Rat := (25 / 2 : Rat)
theorem verify_dcf_cash_net_bridge : (v_bsCash2025A - v_ltDebt2025A) = v_dcfCash := by decide +kernel
#print axioms verify_dcf_cash_net_bridge
theorem verify_dcf_price_per_share : (v_dcfPrice - (1 / 200 : Rat) ≤ (v_ev / v_shares) ∧ (v_ev / v_shares) ≤ v_dcfPrice + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_dcf_price_per_share
theorem reject_disc_2027_wacc125 : ¬ ((v_disc2027E - (1 / 2 : Rat) ≤ ((v_fcff2027E * (100 / 1 : Rat)) / ((100 / 1 : Rat) + v_waccText)) ∧ ((v_fcff2027E * (100 / 1 : Rat)) / ((100 / 1 : Rat) + v_waccText)) ≤ v_disc2027E + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_disc_2027_wacc125
theorem reject_ev_bridge : ¬ ((v_discTotal - (1 / 2 : Rat) ≤ (v_ev - v_dcfCash) ∧ (v_ev - v_dcfCash) ≤ v_discTotal + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_ev_bridge
theorem verify_fy24_growth_claim : (v_g126FY24 - (1 / 2 : Rat) ≤ (((v_rev2024A / v_rev2023A) * (100 / 1 : Rat)) - (100 / 1 : Rat)) ∧ (((v_rev2024A / v_rev2023A) * (100 / 1 : Rat)) - (100 / 1 : Rat)) ≤ v_g126FY24 + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_fy24_growth_claim
theorem reject_fy25_growth_claim : ¬ ((v_g70FY25 - (1 / 2 : Rat) ≤ (((v_rev2025A / v_rev2024A) * (100 / 1 : Rat)) - (100 / 1 : Rat)) ∧ (((v_rev2025A / v_rev2024A) * (100 / 1 : Rat)) - (100 / 1 : Rat)) ≤ v_g70FY25 + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_fy25_growth_claim
theorem verify_fy25_operating_margin_claim : (v_om2025Claim - (1 / 20 : Rat) ≤ ((v_ebit2025A / v_rev2025A) * (100 / 1 : Rat)) ∧ ((v_ebit2025A / v_rev2025A) * (100 / 1 : Rat)) ≤ v_om2025Claim + (1 / 20 : Rat)) := by decide +kernel
#print axioms verify_fy25_operating_margin_claim
theorem verify_fy26_cash_change_identity : ((v_cfo2026E + v_cfi2026E) + v_cff2026E) = v_netChg2026E := by decide +kernel
#print axioms verify_fy26_cash_change_identity
theorem verify_fy26_cfo_bridge : ((v_ni2026E + v_da2026E) + v_dnwcCF2026E) = v_cfo2026E := by decide +kernel
#print axioms verify_fy26_cfo_bridge
theorem reject_fy26_dcf_fcff_bridge : ¬ ((v_fcff2026E - (1 / 2 : Rat) ≤ (((v_ebitda2026E - v_dep2026E) + v_capex2026E) + v_dnwc2026E) ∧ (((v_ebitda2026E - v_dep2026E) + v_capex2026E) + v_dnwc2026E) ≤ v_fcff2026E + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_fy26_dcf_fcff_bridge
theorem verify_fy26_ebit_margin_floor : ((v_ebit2026E / v_rev2026E) * (100 / 1 : Rat)) > v_ebitFloor := by decide +kernel
#print axioms verify_fy26_ebit_margin_floor
theorem verify_fy26_eps_shares : (v_eps2026E - (1 / 200 : Rat) ≤ (v_ni2026E / v_shares) ∧ (v_ni2026E / v_shares) ≤ v_eps2026E + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_fy26_eps_shares
theorem reject_fy26_fcff_vs_cfo_capex : ¬ ((v_fcff2026E - (1 / 2 : Rat) ≤ (v_cfo2026E + v_cfCapex2026E) ∧ (v_cfo2026E + v_cfCapex2026E) ≤ v_fcff2026E + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_fy26_fcff_vs_cfo_capex
theorem verify_fy26_gross_margin_floor : ((v_gp2026E / v_rev2026E) * (100 / 1 : Rat)) > v_gmFloor := by decide +kernel
#print axioms verify_fy26_gross_margin_floor
theorem verify_fy26_growth_claim : (v_g70FY26 - (1 / 2 : Rat) ≤ (((v_rev2026E / v_rev2025A) * (100 / 1 : Rat)) - (100 / 1 : Rat)) ∧ (((v_rev2026E / v_rev2025A) * (100 / 1 : Rat)) - (100 / 1 : Rat)) ≤ v_g70FY26 + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_fy26_growth_claim
theorem reject_net_cash_claim : ¬ ((v_netCashClaim - (1 / 2 : Rat) ≤ ((v_bsCash2025A - v_ltDebt2025A) / (1000 / 1 : Rat)) ∧ ((v_bsCash2025A - v_ltDebt2025A) / (1000 / 1 : Rat)) ≤ v_netCashClaim + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_net_cash_claim
theorem verify_pe_method_price : (v_pePrice - (1 / 2 : Rat) ≤ (v_pe * v_eps2026E) ∧ (v_pe * v_eps2026E) ≤ v_pePrice + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_pe_method_price
theorem verify_pe_multiple_check : (v_pe2026E - (1 / 20 : Rat) ≤ (v_quote / v_eps2026E) ∧ (v_quote / v_eps2026E) ≤ v_pe2026E + (1 / 20 : Rat)) := by decide +kernel
#print axioms verify_pe_multiple_check
theorem reject_tv_gordon_wacc125 : ¬ ((v_tv - (1 / 2 : Rat) ≤ ((v_fcff2031E * ((100 / 1 : Rat) + v_tg)) / (v_waccText - v_tg)) ∧ ((v_fcff2031E * ((100 / 1 : Rat) + v_tg)) / (v_waccText - v_tg)) ≤ v_tv + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_tv_gordon_wacc125
theorem reject_tv_gordon_wacc13 : ¬ ((v_tv - (1 / 2 : Rat) ≤ ((v_fcff2031E * ((100 / 1 : Rat) + v_tg)) / (v_waccTable - v_tg)) ∧ ((v_fcff2031E * ((100 / 1 : Rat) + v_tg)) / (v_waccTable - v_tg)) ≤ v_tv + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_tv_gordon_wacc13
theorem verify_upside_audit : (v_upside - (1 / 20 : Rat) ≤ (((v_pt / v_quote) * (100 / 1 : Rat)) - (100 / 1 : Rat)) ∧ (((v_pt / v_quote) * (100 / 1 : Rat)) - (100 / 1 : Rat)) ≤ v_upside + (1 / 20 : Rat)) := by decide +kernel
#print axioms verify_upside_audit
theorem reject_wacc_text_vs_table : ¬ (v_waccText = v_waccTable) := by decide +kernel
#print axioms reject_wacc_text_vs_table
end alba
namespace henry
-- block 5039 pct
def v_atKd : Rat := (209 / 50 : Rat)
-- block 2024 USDm
def v_auto25 : Rat := (1694 / 1 : Rat)
-- block 5379 multiple
def v_avgMagPE26 : Rat := (2871 / 100 : Rat)
-- block 5305 multiple
def v_avgSemiPE26 : Rat := (398 / 25 : Rat)
-- block 4948 USDm
def v_begIC26 : Rat := (33728 / 1 : Rat)
-- block 5019 ratio
def v_beta : Rat := (193 / 100 : Rat)
-- block 3382 USDm
def v_capex25 : Rat := (-3236 / 1 : Rat)
-- block 3349 USDm
def v_cfo25 : Rat := (64089 / 1 : Rat)
-- block 4910 USDm
def v_chgIC28 : Rat := (1972707 / 50 : Rat)
-- block 3783 pct
def v_cogsPct25 : Rat := (2501 / 100 : Rat)
-- block 3784 pct
def v_cogsPct26 : Rat := (2909 / 100 : Rat)
-- block 1525 pct
def v_cogsRise : Rat := (102 / 25 : Rat)
-- block 2562 USDm
def v_costRev26 : Rat := (70351 / 1 : Rat)
-- block 19 USD
def v_coverPrice : Rat := (101 / 1 : Rat)
-- block 5044 USD
def v_curPrice : Rat := (10149 / 100 : Rat)
-- block 5099 USDm
def v_cvDcf : Rat := (6975759 / 1 : Rat)
-- block 2576 USDm
def v_da26 : Rat := (2170 / 1 : Rat)
-- block 1820 USDm
def v_dc25 : Rat := (115186 / 1 : Rat)
-- block 5133 USD
def v_dcfPrice : Rat := (15227 / 100 : Rat)
-- block 5248 USD
def v_ddmLastFYE : Rat := (4421 / 50 : Rat)
-- block 5251 USD
def v_ddmToday : Rat := (4517 / 50 : Rat)
-- block 5001 USDm
def v_ep26 : Rat := (99073 / 1 : Rat)
-- block 2801 USD
def v_eps26 : Rat := (102 / 25 : Rat)
-- block 2810 USD
def v_epsCv : Rat := (3063 / 100 : Rat)
-- block 5022 pct
def v_erp : Rat := (5 / 1 : Rat)
-- block 5832 USDm
def v_esopValue : Rat := (15736 / 1 : Rat)
-- block 5115 USDm
def v_excessCash : Rat := (1960 / 1 : Rat)
-- block 4918 USDm
def v_fcf25 : Rat := (66937 / 1 : Rat)
-- block 5088 USDm
def v_fcf26 : Rat := (74057 / 1 : Rat)
-- block 5090 USDm
def v_fcf28 : Rat := (227654 / 1 : Rat)
-- block 5097 USDm
def v_fcf35 : Rat := (629508 / 1 : Rat)
-- block 5224 USD
def v_futurePrice : Rat := (28053 / 100 : Rat)
-- block 1940 USDm
def v_gaming25 : Rat := (11350 / 1 : Rat)
-- block 5068 pct
def v_gcv : Rat := (5 / 1 : Rat)
-- block 3840 pct
def v_gm26 : Rat := (7001 / 100 : Rat)
-- block 2618 USDm
def v_gp26 : Rat := (169333 / 1 : Rat)
-- block 4631 USDm
def v_ic27 : Rat := (101853 / 1 : Rat)
-- block 4632 USDm
def v_ic28 : Rat := (141307 / 1 : Rat)
-- block 5160 USDm
def v_icLastFYE : Rat := (33728 / 1 : Rat)
-- block 5403 USD
def v_impliedMag26 : Rat := (2341 / 20 : Rat)
-- block 5412 USD
def v_impliedPeerPE26 : Rat := (9097 / 100 : Rat)
-- block 5394 USD
def v_impliedSemi26 : Rat := (6489 / 100 : Rat)
-- block 5130 USD
def v_intrinsicFYE : Rat := (3726 / 25 : Rat)
-- block 5025 pct
def v_ke : Rat := (1397 / 100 : Rat)
-- block 5117 USDm
def v_mktSec : Rat := (34621 / 1 : Rat)
-- block 5057 USDm
def v_mvDebt : Rat := (9982 / 1 : Rat)
-- block 5046 USDm
def v_mvEquity : Rat := (2484171 / 1 : Rat)
-- block 5060 USDm
def v_mvFirm : Rat := (2494153 / 1 : Rat)
-- block 3262 USDm
def v_ni25 : Rat := (72880 / 1 : Rat)
-- block 2787 USDm
def v_ni26 : Rat := (100373 / 1 : Rat)
-- block 4008 pct
def v_nm25 : Rat := (1117 / 20 : Rat)
-- block 4009 pct
def v_nm26 : Rat := (83 / 2 : Rat)
-- block 4898 USDm
def v_noplat26 : Rat := (103773 / 1 : Rat)
-- block 4900 USDm
def v_noplat28 : Rat := (267108 / 1 : Rat)
-- block 4907 USDm
def v_noplat35 : Rat := (636479 / 1 : Rat)
-- block 2066 USDm
def v_oem25 : Rat := (389 / 1 : Rat)
-- block 3910 pct
def v_om25 : Rat := (3121 / 50 : Rat)
-- block 3911 pct
def v_om26 : Rat := (1254 / 25 : Rat)
-- block 2688 USDm
def v_opInc25 : Rat := (81453 / 1 : Rat)
-- block 2689 USDm
def v_opInc26 : Rat := (121308 / 1 : Rat)
-- block 3141 USDm
def v_otherLTL : Rat := (4245 / 1 : Rat)
-- block 5218 multiple
def v_peCv : Rat := (229 / 25 : Rat)
-- block 2759 USDm
def v_pretax26 : Rat := (122705 / 1 : Rat)
-- block 5034 pct
def v_pretaxKd : Rat := (511 / 100 : Rat)
-- block 1982 USDm
def v_proviz25 : Rat := (1878 / 1 : Rat)
-- block 5158 USDm
def v_pvEpSum : Rat := (3648305 / 1 : Rat)
-- block 5101 USDm
def v_pvFcf26 : Rat := (64999 / 1 : Rat)
-- block 5055 USDm
def v_pvLeases : Rat := (1519 / 1 : Rat)
-- block 2632 USDm
def v_rd25 : Rat := (12914 / 1 : Rat)
-- block 2633 USDm
def v_rd26 : Rat := (40769 / 1 : Rat)
-- block 1588 USDbn
def v_rdAddl : Rat := (27 / 1 : Rat)
-- block 3855 pct
def v_rdPct26 : Rat := (843 / 50 : Rat)
-- block 4388 USDm
def v_rev24 : Rat := (60922 / 1 : Rat)
-- block 4389 USDm
def v_rev25 : Rat := (130497 / 1 : Rat)
-- block 4390 USDm
def v_rev26 : Rat := (241854 / 1 : Rat)
-- block 2118 pct
def v_revGrowth25 : Rat := (571 / 5 : Rat)
-- block 2119 pct
def v_revGrowth26 : Rat := (8533 / 100 : Rat)
-- block 5016 pct
def v_rf : Rat := (433 / 100 : Rat)
-- block 4960 pct
def v_roic26 : Rat := (7692 / 25 : Rat)
-- block 4969 pct
def v_roic35 : Rat := (6027 / 25 : Rat)
-- block 2647 USDm
def v_sga26 : Rat := (7256 / 1 : Rat)
-- block 5127 sharesM
def v_sharesDcf : Rat := (24760 / 1 : Rat)
-- block 5042 sharesM
def v_sharesWacc : Rat := (24477 / 1 : Rat)
-- block 10 USD
def v_target : Rat := (152 / 1 : Rat)
-- block 2773 USDm
def v_taxExp26 : Rat := (22332 / 1 : Rat)
-- block 5037 pct
def v_taxRate : Rat := (18 / 1 : Rat)
-- block 4502 pct
def v_taxRateVD : Rat := (20 / 1 : Rat)
-- block 3042 USDm
def v_totAssets26 : Rat := (254081 / 1 : Rat)
-- block 3224 USDm
def v_totEq26 : Rat := (178581 / 1 : Rat)
-- block 3156 USDm
def v_totLiab26 : Rat := (75500 / 1 : Rat)
-- block 5053 USDm
def v_totalDebt : Rat := (8463 / 1 : Rat)
-- block 24 pct
def v_upside : Rat := (50 / 1 : Rat)
-- block 5125 USDm
def v_valueEquity : Rat := (3690170 / 1 : Rat)
-- block 5112 USDm
def v_valueOpAssets : Rat := (3682032 / 1 : Rat)
-- block 5058 pct
def v_wD : Rat := (2 / 5 : Rat)
-- block 5047 pct
def v_wE : Rat := (498 / 5 : Rat)
-- block 5063 pct
def v_wacc : Rat := (1393 / 100 : Rat)
-- block 2829 sharesM
def v_wavg26 : Rat := (24619 / 1 : Rat)
theorem reject_at_kd : ¬ ((v_atKd - (1 / 200 : Rat) ≤ ((v_pretaxKd * ((100 / 1 : Rat) - v_taxRate)) / (100 / 1 : Rat)) ∧ ((v_pretaxKd * ((100 / 1 : Rat) - v_taxRate)) / (100 / 1 : Rat)) ≤ v_atKd + (1 / 200 : Rat))) := by decide +kernel
#print axioms reject_at_kd
theorem verify_bs_balance_2026 : (v_totLiab26 + v_totEq26) = v_totAssets26 := by decide +kernel
#print axioms verify_bs_balance_2026
theorem reject_capm_ke : ¬ ((v_ke - (1 / 200 : Rat) ≤ (v_rf + (v_beta * v_erp)) ∧ (v_rf + (v_beta * v_erp)) ≤ v_ke + (1 / 200 : Rat))) := by decide +kernel
#print axioms reject_capm_ke
theorem reject_chg_ic_2028 : ¬ ((v_chgIC28 - (1 / 200 : Rat) ≤ (v_ic28 - v_ic27) ∧ (v_ic28 - v_ic27) ≤ v_chgIC28 + (1 / 200 : Rat))) := by decide +kernel
#print axioms reject_chg_ic_2028
theorem verify_cogs_rise_2026 : (v_cogsPct26 - v_cogsPct25) = v_cogsRise := by decide +kernel
#print axioms verify_cogs_rise_2026
theorem reject_cv_terminal_fcf : ¬ ((v_cvDcf - (1 / 2 : Rat) ≤ ((v_fcf35 * ((100 / 1 : Rat) + v_gcv)) / (v_wacc - v_gcv)) ∧ ((v_fcf35 * ((100 / 1 : Rat) + v_gcv)) / (v_wacc - v_gcv)) ≤ v_cvDcf + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_cv_terminal_fcf
theorem reject_cv_terminal_noplat : ¬ ((v_cvDcf - (1 / 2 : Rat) ≤ (((v_noplat35 * ((1 / 1 : Rat) - (v_gcv / v_roic35))) * (100 / 1 : Rat)) / (v_wacc - v_gcv)) ∧ (((v_noplat35 * ((1 / 1 : Rat) - (v_gcv / v_roic35))) * (100 / 1 : Rat)) / (v_wacc - v_gcv)) ≤ v_cvDcf + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_cv_terminal_noplat
theorem reject_dcf_equity_bridge : ¬ ((v_valueEquity - (1 / 2 : Rat) ≤ (((((v_valueOpAssets + v_excessCash) + v_mktSec) - v_totalDebt) - v_otherLTL) - v_esopValue) ∧ (((((v_valueOpAssets + v_excessCash) + v_mktSec) - v_totalDebt) - v_otherLTL) - v_esopValue) ≤ v_valueEquity + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_dcf_equity_bridge
theorem verify_dcf_per_share : (v_intrinsicFYE - (1 / 200 : Rat) ≤ (v_valueEquity / v_sharesDcf) ∧ (v_valueEquity / v_sharesDcf) ≤ v_intrinsicFYE + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_dcf_per_share
theorem reject_ep_2026 : ¬ ((v_ep26 - (1 / 2 : Rat) ≤ (v_noplat26 - ((v_begIC26 * v_wacc) / (100 / 1 : Rat))) ∧ (v_noplat26 - ((v_begIC26 * v_wacc) / (100 / 1 : Rat))) ≤ v_ep26 + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_ep_2026
theorem reject_ep_bridge : ¬ ((v_valueOpAssets - (1 / 2 : Rat) ≤ (v_pvEpSum + v_icLastFYE) ∧ (v_pvEpSum + v_icLastFYE) ≤ v_valueOpAssets + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_ep_bridge
theorem verify_eps_2026 : (v_eps26 - (1 / 200 : Rat) ≤ (v_ni26 / v_wavg26) ∧ (v_ni26 / v_wavg26) ≤ v_eps26 + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_eps_2026
theorem verify_fcf_2028 : (v_fcf28 - (1 / 2 : Rat) ≤ (v_noplat28 - v_chgIC28) ∧ (v_noplat28 - v_chgIC28) ≤ v_fcf28 + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_fcf_2028
theorem reject_fcf_def_2025 : ¬ ((v_fcf25 - (1 / 2 : Rat) ≤ (v_cfo25 + v_capex25) ∧ (v_cfo25 + v_capex25) ≤ v_fcf25 + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_fcf_def_2025
theorem verify_gm_2026 : (v_gm26 - (1 / 200 : Rat) ≤ ((v_gp26 / v_rev26) * (100 / 1 : Rat)) ∧ ((v_gp26 / v_rev26) * (100 / 1 : Rat)) ≤ v_gm26 + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_gm_2026
theorem verify_gp_bridge_2026 : ((v_rev26 - v_costRev26) - v_da26) = v_gp26 := by decide +kernel
#print axioms verify_gp_bridge_2026
theorem reject_gp_naive_2026 : ¬ ((v_gp26 - (1 / 2 : Rat) ≤ (v_rev26 - v_costRev26) ∧ (v_rev26 - v_costRev26) ≤ v_gp26 + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_gp_naive_2026
theorem verify_mv_debt : (v_totalDebt + v_pvLeases) = v_mvDebt := by decide +kernel
#print axioms verify_mv_debt
theorem verify_mv_equity : (v_mvEquity - (1 / 2 : Rat) ≤ (v_sharesWacc * v_curPrice) ∧ (v_sharesWacc * v_curPrice) ≤ v_mvEquity + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_mv_equity
theorem verify_mv_firm : (v_mvEquity + v_mvDebt) = v_mvFirm := by decide +kernel
#print axioms verify_mv_firm
theorem verify_nm_2025 : (v_nm25 - (1 / 200 : Rat) ≤ ((v_ni25 / v_rev25) * (100 / 1 : Rat)) ∧ ((v_ni25 / v_rev25) * (100 / 1 : Rat)) ≤ v_nm25 + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_nm_2025
theorem verify_nm_2026 : (v_nm26 - (1 / 200 : Rat) ≤ ((v_ni26 / v_rev26) * (100 / 1 : Rat)) ∧ ((v_ni26 / v_rev26) * (100 / 1 : Rat)) ≤ v_nm26 + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_nm_2026
theorem verify_om_2025 : (v_om25 - (1 / 200 : Rat) ≤ ((v_opInc25 / v_rev25) * (100 / 1 : Rat)) ∧ ((v_opInc25 / v_rev25) * (100 / 1 : Rat)) ≤ v_om25 + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_om_2025
theorem verify_om_2026 : (v_om26 - (1 / 200 : Rat) ≤ ((v_opInc26 / v_rev26) * (100 / 1 : Rat)) ∧ ((v_opInc26 / v_rev26) * (100 / 1 : Rat)) ≤ v_om26 + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_om_2026
theorem verify_opex_bridge_2026 : ((v_gp26 - v_rd26) - v_sga26) = v_opInc26 := by decide +kernel
#print axioms verify_opex_bridge_2026
theorem reject_pe_cv_ddm : ¬ ((v_futurePrice - (1 / 200 : Rat) ≤ (v_peCv * v_epsCv) ∧ (v_peCv * v_epsCv) ≤ v_futurePrice + (1 / 200 : Rat))) := by decide +kernel
#print axioms reject_pe_cv_ddm
theorem reject_pv_fcf_2026 : ¬ ((v_pvFcf26 - (1 / 2 : Rat) ≤ (v_fcf26 / ((1 / 1 : Rat) + (v_wacc / (100 / 1 : Rat)))) ∧ (v_fcf26 / ((1 / 1 : Rat) + (v_wacc / (100 / 1 : Rat)))) ≤ v_pvFcf26 + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_pv_fcf_2026
theorem reject_rd_addl_2026 : ¬ ((v_rdAddl - (1 / 2 : Rat) ≤ ((v_rd26 - v_rd25) / (1000 / 1 : Rat)) ∧ ((v_rd26 - v_rd25) / (1000 / 1 : Rat)) ≤ v_rdAddl + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_rd_addl_2026
theorem verify_rd_pct_2026 : (v_rdPct26 - (1 / 200 : Rat) ≤ ((v_rd26 / v_rev26) * (100 / 1 : Rat)) ∧ ((v_rd26 / v_rev26) * (100 / 1 : Rat)) ≤ v_rdPct26 + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_rd_pct_2026
theorem reject_rel_mag_26 : ¬ ((v_impliedMag26 - (1 / 200 : Rat) ≤ (v_avgMagPE26 * v_eps26) ∧ (v_avgMagPE26 * v_eps26) ≤ v_impliedMag26 + (1 / 200 : Rat))) := by decide +kernel
#print axioms reject_rel_mag_26
theorem reject_rel_peer_26 : ¬ ((v_impliedPeerPE26 - (1 / 200 : Rat) ≤ (((v_avgSemiPE26 + v_avgMagPE26) / ((1 / 1 : Rat) + (1 / 1 : Rat))) * v_eps26) ∧ (((v_avgSemiPE26 + v_avgMagPE26) / ((1 / 1 : Rat) + (1 / 1 : Rat))) * v_eps26) ≤ v_impliedPeerPE26 + (1 / 200 : Rat))) := by decide +kernel
#print axioms reject_rel_peer_26
theorem reject_rel_semi_26 : ¬ ((v_impliedSemi26 - (1 / 200 : Rat) ≤ (v_avgSemiPE26 * v_eps26) ∧ (v_avgSemiPE26 * v_eps26) ≤ v_impliedSemi26 + (1 / 200 : Rat))) := by decide +kernel
#print axioms reject_rel_semi_26
theorem verify_rev_growth_2025 : (v_revGrowth25 - (1 / 200 : Rat) ≤ (((v_rev25 / v_rev24) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ∧ (((v_rev25 / v_rev24) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ≤ v_revGrowth25 + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_rev_growth_2025
theorem verify_rev_growth_2026 : (v_revGrowth26 - (1 / 200 : Rat) ≤ (((v_rev26 / v_rev25) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ∧ (((v_rev26 / v_rev25) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ≤ v_revGrowth26 + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_rev_growth_2026
theorem verify_roic_2026 : (v_roic26 - (1 / 200 : Rat) ≤ ((v_noplat26 / v_begIC26) * (100 / 1 : Rat)) ∧ ((v_noplat26 / v_begIC26) * (100 / 1 : Rat)) ≤ v_roic26 + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_roic_2026
theorem verify_roll_forward_ddm : (v_ddmToday - (1 / 200 : Rat) ≤ ((v_ddmLastFYE * v_dcfPrice) / v_intrinsicFYE) ∧ ((v_ddmLastFYE * v_dcfPrice) / v_intrinsicFYE) ≤ v_ddmToday + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_roll_forward_ddm
theorem verify_seg_sum_2025 : ((((v_dc25 + v_gaming25) + v_proviz25) + v_auto25) + v_oem25) = v_rev25 := by decide +kernel
#print axioms verify_seg_sum_2025
theorem verify_target_vs_dcf : (v_target - (1 / 2 : Rat) ≤ v_dcfPrice ∧ v_dcfPrice ≤ v_target + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_target_vs_dcf
theorem reject_tax_2026 : ¬ ((v_taxRateVD - (1 / 200 : Rat) ≤ ((v_taxExp26 / v_pretax26) * (100 / 1 : Rat)) ∧ ((v_taxExp26 / v_pretax26) * (100 / 1 : Rat)) ≤ v_taxRateVD + (1 / 200 : Rat))) := by decide +kernel
#print axioms reject_tax_2026
theorem verify_upside_cover : (v_upside - (1 / 2 : Rat) ≤ (((v_target / v_coverPrice) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ∧ (((v_target / v_coverPrice) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ≤ v_upside + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_upside_cover
theorem verify_upside_cur : (v_upside - (1 / 2 : Rat) ≤ (((v_target / v_curPrice) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ∧ (((v_target / v_curPrice) - (1 / 1 : Rat)) * (100 / 1 : Rat)) ≤ v_upside + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_upside_cur
theorem verify_w_d : (v_wD - (1 / 200 : Rat) ≤ ((v_mvDebt / v_mvFirm) * (100 / 1 : Rat)) ∧ ((v_mvDebt / v_mvFirm) * (100 / 1 : Rat)) ≤ v_wD + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_w_d
theorem verify_w_e : (v_wE - (1 / 200 : Rat) ≤ ((v_mvEquity / v_mvFirm) * (100 / 1 : Rat)) ∧ ((v_mvEquity / v_mvFirm) * (100 / 1 : Rat)) ≤ v_wE + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_w_e
theorem verify_wacc_weights : (v_wacc - (1 / 200 : Rat) ≤ (((v_wE * v_ke) + (v_wD * v_atKd)) / (100 / 1 : Rat)) ∧ (((v_wE * v_ke) + (v_wD * v_atKd)) / (100 / 1 : Rat)) ≤ v_wacc + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_wacc_weights
end henry
namespace iowa
-- block 3109 pct
def v_at_cod : Rat := (96 / 25 : Rat)
-- block 3339 multiple
def v_avg_pe25 : Rat := (1351 / 20 : Rat)
-- block 3340 multiple
def v_avg_pe26 : Rat := (3671 / 100 : Rat)
-- block 3090 ratio
def v_beta : Rat := (59 / 25 : Rat)
-- block 3182 USDm
def v_cash_adj : Rat := (37120 / 1 : Rat)
-- block 2234 USDm
def v_cash_begin : Rat := (8589 / 1 : Rat)
-- block 2244 USDm
def v_cash_end : Rat := (48579 / 1 : Rat)
-- block 2153 USDm
def v_cfi2026 : Rat := (-3942 / 1 : Rat)
-- block 2102 USDm
def v_cfo2026 : Rat := (71998 / 1 : Rat)
-- block 1311 USDm
def v_cn2025 : Rat := (116193 / 1 : Rat)
-- block 1312 USDm
def v_cn2026 : Rat := (209147 / 1 : Rat)
-- block 1416 pct
def v_cn_g2026 : Rat := (80 / 1 : Rat)
-- block 1354 pct
def v_cn_sh2025 : Rat := (89 / 1 : Rat)
-- block 3104 pct
def v_cod_pre : Rat := (123 / 25 : Rat)
-- block 3096 pct
def v_coe : Rat := (761 / 50 : Rat)
-- block 2288 pct
def v_cor2026 : Rat := (-1429 / 50 : Rat)
-- block 12 USD
def v_cur_price : Rat := (9109 / 50 : Rat)
-- block 3167 USDm
def v_cv_dcf : Rat := (8439564 / 1 : Rat)
-- block 3261 pct
def v_cv_eps_g : Rat := (5 / 1 : Rat)
-- block 3263 pct
def v_cv_roe : Rat := (1313 / 50 : Rat)
-- block 3138 pct
def v_cvg_noplat : Rat := (5 / 1 : Rat)
-- block 2308 pct
def v_da2026 : Rat := (-19 / 20 : Rat)
-- block 3270 USD
def v_eps_cv : Rat := (4343 / 100 : Rat)
-- block 3190 USDm
def v_eqval_dcf : Rat := (4249310 / 1 : Rat)
-- block 3093 pct
def v_erp : Rat := (19 / 4 : Rat)
-- block 3165 USDm
def v_fcf2034 : Rat := (867877 / 1 : Rat)
-- block 3272 USD
def v_fut_price : Rat := (34399 / 100 : Rat)
-- block 2328 pct
def v_gp2026 : Rat := (7047 / 100 : Rat)
-- block 1326 USDm
def v_gr2025 : Rat := (14304 / 1 : Rat)
-- block 1327 USDm
def v_gr2026 : Rat := (16450 / 1 : Rat)
-- block 3223 USDm
def v_ic_last : Rat := (36561 / 1 : Rat)
-- block 3188 USDm
def v_lease_dcf : Rat := (-1704 / 1 : Rat)
-- block 3184 USDm
def v_mktsec_dcf : Rat := (35888 / 1 : Rat)
-- block 3117 USDm
def v_mv_equity : Rat := (4538770 / 1 : Rat)
-- block 3115 USD
def v_mv_price : Rat := (18543 / 100 : Rat)
-- block 3113 sharesM
def v_mv_shares : Rat := (24477 / 1 : Rat)
-- block 2224 USDm
def v_net_cash_inc : Rat := (39990 / 1 : Rat)
-- block 2022 USDm
def v_ni2026 : Rat := (85787 / 1 : Rat)
-- block 2584 pct
def v_npm2026 : Rat := (3803 / 100 : Rat)
-- block 3343 USD
def v_nvda_eps25 : Rat := (297 / 100 : Rat)
-- block 3344 USD
def v_nvda_eps26 : Rat := (88 / 25 : Rat)
-- block 3268 multiple
def v_pe_cv : Rat := (198 / 25 : Rat)
-- block 3196 USD
def v_price_today : Rat := (9911 / 50 : Rat)
-- block 3221 USDm
def v_pv_ep_total : Rat := (4168477 / 1 : Rat)
-- block 3349 USD
def v_rel25 : Rat := (10031 / 50 : Rat)
-- block 3351 USD
def v_rel26 : Rat := (3233 / 25 : Rat)
-- block 1337 USDm
def v_rev2025 : Rat := (130497 / 1 : Rat)
-- block 1338 USDm
def v_rev2026 : Rat := (225597 / 1 : Rat)
-- block 1456 pct
def v_rev_g2026 : Rat := (729 / 10 : Rat)
-- block 3087 pct
def v_rf : Rat := (201 / 50 : Rat)
-- block 3192 sharesM
def v_shares_dcf : Rat := (24231 / 1 : Rat)
-- block 15 USD
def v_target : Rat := (9911 / 50 : Rat)
-- block 3107 pct
def v_tax : Rat := (22 / 1 : Rat)
-- block 20 pct
def v_upside : Rat := (44 / 5 : Rat)
-- block 3179 USDm
def v_voa_dcf : Rat := (4205037 / 1 : Rat)
-- block 3225 USDm
def v_voa_ep : Rat := (4205037 / 1 : Rat)
-- block 3133 pct
def v_wacc : Rat := (757 / 50 : Rat)
-- block 3128 pct
def v_wd : Rat := (37 / 50 : Rat)
-- block 3118 pct
def v_we : Rat := (4963 / 50 : Rat)
theorem verify_cash_roll_2026 : (v_cash_end - v_cash_begin) = v_net_cash_inc := by decide +kernel
#print axioms verify_cash_roll_2026
theorem verify_cn_growth_2026 : (v_cn_g2026 - (1 / 20 : Rat) ≤ (((v_cn2026 - v_cn2025) / v_cn2025) * (100 / 1 : Rat)) ∧ (((v_cn2026 - v_cn2025) / v_cn2025) * (100 / 1 : Rat)) ≤ v_cn_g2026 + (1 / 20 : Rat)) := by decide +kernel
#print axioms verify_cn_growth_2026
theorem verify_cn_share_2025 : (v_cn_sh2025 - (1 / 20 : Rat) ≤ ((v_cn2025 / v_rev2025) * (100 / 1 : Rat)) ∧ ((v_cn2025 / v_rev2025) * (100 / 1 : Rat)) ≤ v_cn_sh2025 + (1 / 20 : Rat)) := by decide +kernel
#print axioms verify_cn_share_2025
theorem verify_cod_aftertax : (v_at_cod - (1 / 200 : Rat) ≤ ((v_cod_pre * ((100 / 1 : Rat) - v_tax)) / (100 / 1 : Rat)) ∧ ((v_cod_pre * ((100 / 1 : Rat) - v_tax)) / (100 / 1 : Rat)) ≤ v_at_cod + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_cod_aftertax
theorem reject_coe_capm : ¬ ((v_coe - (1 / 200 : Rat) ≤ (v_rf + (v_beta * v_erp)) ∧ (v_rf + (v_beta * v_erp)) ≤ v_coe + (1 / 200 : Rat))) := by decide +kernel
#print axioms reject_coe_capm
theorem reject_dcf_cv_gordon : ¬ ((v_cv_dcf - (1 / 2 : Rat) ≤ ((v_fcf2034 * ((100 / 1 : Rat) + v_cvg_noplat)) / (v_wacc - v_cvg_noplat)) ∧ ((v_fcf2034 * ((100 / 1 : Rat) + v_cvg_noplat)) / (v_wacc - v_cvg_noplat)) ≤ v_cv_dcf + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_dcf_cv_gordon
theorem verify_ddm_cv_pe : (v_pe_cv - (1 / 200 : Rat) ≤ ((((1 / 1 : Rat) - (v_cv_eps_g / v_cv_roe)) * (100 / 1 : Rat)) / (v_coe - v_cv_eps_g)) ∧ ((((1 / 1 : Rat) - (v_cv_eps_g / v_cv_roe)) * (100 / 1 : Rat)) / (v_coe - v_cv_eps_g)) ≤ v_pe_cv + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_ddm_cv_pe
theorem reject_ddm_future_price : ¬ ((v_fut_price - (1 / 200 : Rat) ≤ (v_eps_cv * v_pe_cv) ∧ (v_eps_cv * v_pe_cv) ≤ v_fut_price + (1 / 200 : Rat))) := by decide +kernel
#print axioms reject_ddm_future_price
theorem reject_ep_voa : ¬ ((v_voa_ep - (1 / 2 : Rat) ≤ (v_pv_ep_total + v_ic_last) ∧ (v_pv_ep_total + v_ic_last) ≤ v_voa_ep + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_ep_voa
theorem verify_gm_bridge_2026 : (((100 / 1 : Rat) + v_cor2026) + v_da2026) = v_gp2026 := by decide +kernel
#print axioms verify_gm_bridge_2026
theorem verify_mv_equity : (v_mv_equity - (1 / 2 : Rat) ≤ (v_mv_shares * v_mv_price) ∧ (v_mv_shares * v_mv_price) ≤ v_mv_equity + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_mv_equity
theorem verify_npm_2026 : (v_npm2026 - (1 / 200 : Rat) ≤ ((v_ni2026 / v_rev2026) * (100 / 1 : Rat)) ∧ ((v_ni2026 / v_rev2026) * (100 / 1 : Rat)) ≤ v_npm2026 + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_npm_2026
theorem verify_rel_value_2025 : (v_rel25 - (1 / 200 : Rat) ≤ (v_nvda_eps25 * v_avg_pe25) ∧ (v_nvda_eps25 * v_avg_pe25) ≤ v_rel25 + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_rel_value_2025
theorem reject_rel_value_2026 : ¬ ((v_rel26 - (1 / 200 : Rat) ≤ (v_nvda_eps26 * v_avg_pe26) ∧ (v_nvda_eps26 * v_avg_pe26) ≤ v_rel26 + (1 / 200 : Rat))) := by decide +kernel
#print axioms reject_rel_value_2026
theorem verify_rev_growth_2026 : (v_rev_g2026 - (1 / 20 : Rat) ≤ (((v_rev2026 - v_rev2025) / v_rev2025) * (100 / 1 : Rat)) ∧ (((v_rev2026 - v_rev2025) / v_rev2025) * (100 / 1 : Rat)) ≤ v_rev_g2026 + (1 / 20 : Rat)) := by decide +kernel
#print axioms verify_rev_growth_2026
theorem verify_rev_sum_2026 : (v_cn2026 + v_gr2026) = v_rev2026 := by decide +kernel
#print axioms verify_rev_sum_2026
theorem verify_target_equals_dcf : v_price_today = v_target := by decide +kernel
#print axioms verify_target_equals_dcf
theorem reject_today_price_vs_equity : ¬ ((v_eqval_dcf - (1 / 2 : Rat) ≤ (v_price_today * v_shares_dcf) ∧ (v_price_today * v_shares_dcf) ≤ v_eqval_dcf + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_today_price_vs_equity
theorem verify_upside_audit : (v_upside - (1 / 20 : Rat) ≤ (((v_target - v_cur_price) / v_cur_price) * (100 / 1 : Rat)) ∧ (((v_target - v_cur_price) / v_cur_price) * (100 / 1 : Rat)) ≤ v_upside + (1 / 20 : Rat)) := by decide +kernel
#print axioms verify_upside_audit
theorem verify_wacc_weights : (v_wacc - (1 / 200 : Rat) ≤ (((v_coe * v_we) / (100 / 1 : Rat)) + ((v_at_cod * v_wd) / (100 / 1 : Rat))) ∧ (((v_coe * v_we) / (100 / 1 : Rat)) + ((v_at_cod * v_wd) / (100 / 1 : Rat))) ≤ v_wacc + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_wacc_weights
end iowa
namespace sigma
-- block 3787 USDm
def v_begcash26 : Rat := (8589 / 1 : Rat)
-- block 3487 USDm
def v_cash25 : Rat := (43210 / 1 : Rat)
-- block 3702 USDm
def v_cfo26 : Rat := (77420 / 1 : Rat)
-- block 3679 USDm
def v_cfop26 : Rat := (80963 / 1 : Rat)
-- block 3279 USDm
def v_cogs26 : Rat := (-47833 / 1 : Rat)
-- block 36 USDm
def v_cons26 : Rat := (199670 / 1 : Rat)
-- block 3324 USDm
def v_ebit26 : Rat := (134636 / 1 : Rat)
-- block 3795 USDm
def v_endcash26 : Rat := (23009 / 1 : Rat)
-- block 49 USD
def v_eps469 : Rat := (469 / 100 : Rat)
-- block 3771 USDm
def v_fcf25 : Rat := (43210 / 1 : Rat)
-- block 3772 USDm
def v_fcf26 : Rat := (151407 / 1 : Rat)
-- block 3438 pct
def v_gap64 : Rat := (32 / 5 : Rat)
-- block 3276 pct
def v_gr31 : Rat := (31 / 1 : Rat)
-- block 3275 pct
def v_gr63 : Rat := (63 / 1 : Rat)
-- block 3121 USDbn
def v_imp72 : Rat := (36 / 5 : Rat)
-- block 4071 USD
def v_iv218 : Rat := (218 / 1 : Rat)
-- block 19 USD
def v_iv223 : Rat := (223 / 1 : Rat)
-- block 3764 USDm
def v_netcf26 : Rat := (14420 / 1 : Rat)
-- block 3333 USDm
def v_netint26 : Rat := (2462 / 1 : Rat)
-- block 3365 USDm
def v_np26 : Rat := (114477 / 1 : Rat)
-- block 3694 USDm
def v_oth26 : Rat := (4200 / 1 : Rat)
-- block 3226 USDbn
def v_patpv : Rat := (2067 / 50 : Rat)
-- block 3223 pct
def v_patrate : Rat := (6 / 1 : Rat)
-- block 3221 USDbn
def v_patrev : Rat := (221 / 2 : Rat)
-- block 3224 USDbn
def v_patval : Rat := (663 / 100 : Rat)
-- block 3969 multiple
def v_pe221 : Rat := (221 / 10 : Rat)
-- block 95 multiple
def v_pe307 : Rat := (307 / 10 : Rat)
-- block 3970 multiple
def v_peg052 : Rat := (13 / 25 : Rat)
-- block 3971 multiple
def v_peg057 : Rat := (57 / 100 : Rat)
-- block 3233 pct
def v_prem25 : Rat := (25 / 1 : Rat)
-- block 3234 USDbn
def v_premimp : Rat := (103 / 10 : Rat)
-- block 3342 USDm
def v_pretax26 : Rat := (137099 / 1 : Rat)
-- block 3122 USDbn
def v_prot120 : Rat := (120 / 1 : Rat)
-- block 4 USD
def v_px143 : Rat := (2877 / 20 : Rat)
-- block 4072 USD
def v_px144 : Rat := (144 / 1 : Rat)
-- block 3297 USDm
def v_rd26 : Rat := (-25500 / 1 : Rat)
-- block 3270 USDm
def v_rev25 : Rat := (130500 / 1 : Rat)
-- block 3271 USDm
def v_rev26 : Rat := (212500 / 1 : Rat)
-- block 3272 USDm
def v_rev27 : Rat := (279262 / 1 : Rat)
-- block 3288 USDm
def v_sga26 : Rat := (-4531 / 1 : Rat)
-- block 3412 sharesM
def v_shb26 : Rat := (24170 / 1 : Rat)
-- block 3417 sharesM
def v_shfd26 : Rat := (24420 / 1 : Rat)
-- block 2200 USDbn
def v_tamG24 : Rat := (368 / 1 : Rat)
-- block 2201 USDbn
def v_tamG25 : Rat := (495 / 1 : Rat)
-- block 2203 pct
def v_tamgr25 : Rat := (172 / 5 : Rat)
-- block 3351 pct
def v_taxr26 : Rat := (33 / 2 : Rat)
-- block 770 USDbn
def v_top4_25 : Rat := (220 / 1 : Rat)
-- block 773 USDbn
def v_top4_26 : Rat := (405 / 1 : Rat)
-- block 4071 pct
def v_up52 : Rat := (52 / 1 : Rat)
-- block 539 pct
def v_up55 : Rat := (55 / 1 : Rat)
theorem verify_cash_bridge_fy26 : (v_begcash26 + v_netcf26) = v_endcash26 := by decide +kernel
#print axioms verify_cash_bridge_fy26
theorem verify_ebit_build_fy26 : (((v_rev26 + v_cogs26) + v_sga26) + v_rd26) = v_ebit26 := by decide +kernel
#print axioms verify_ebit_build_fy26
theorem verify_eps_fd_fy26 : (v_eps469 - (1 / 200 : Rat) ≤ (v_np26 / v_shfd26) ∧ (v_np26 / v_shfd26) ≤ v_eps469 + (1 / 200 : Rat)) := by decide +kernel
#print axioms verify_eps_fd_fy26
theorem verify_fcf_equals_cash_balance : v_fcf25 = v_cash25 := by decide +kernel
#print axioms verify_fcf_equals_cash_balance
theorem verify_fcf_exceeds_cfo : v_fcf26 > v_cfo26 := by decide +kernel
#print axioms verify_fcf_exceeds_cfo
theorem verify_patent_premium_25 : (v_premimp - (1 / 20 : Rat) ≤ ((v_patpv * v_prem25) / (100 / 1 : Rat)) ∧ ((v_patpv * v_prem25) / (100 / 1 : Rat)) ≤ v_premimp + (1 / 20 : Rat)) := by decide +kernel
#print axioms verify_patent_premium_25
theorem verify_patent_royalty_fig71 : ((v_prot120 * v_patrate) / (100 / 1 : Rat)) = v_imp72 := by decide +kernel
#print axioms verify_patent_royalty_fig71
theorem verify_patent_royalty_s712 : ((v_patrev * v_patrate) / (100 / 1 : Rat)) = v_patval := by decide +kernel
#print axioms verify_patent_royalty_s712
theorem verify_pe_from_price_eps : (v_pe307 - (1 / 20 : Rat) ≤ (v_px143 / v_eps469) ∧ (v_px143 / v_eps469) ≤ v_pe307 + (1 / 20 : Rat)) := by decide +kernel
#print axioms verify_pe_from_price_eps
theorem reject_pretax_bridge_fy26 : ¬ ((v_pretax26 - (1 / 2 : Rat) ≤ (v_ebit26 + v_netint26) ∧ (v_ebit26 + v_netint26) ≤ v_pretax26 + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_pretax_bridge_fy26
theorem verify_rev_growth_fy26 : (v_gr63 - (1 / 2 : Rat) ≤ (((v_rev26 * (100 / 1 : Rat)) / v_rev25) - (100 / 1 : Rat)) ∧ (((v_rev26 * (100 / 1 : Rat)) / v_rev25) - (100 / 1 : Rat)) ≤ v_gr63 + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_rev_growth_fy26
theorem verify_rev_growth_fy27 : (v_gr31 - (1 / 2 : Rat) ≤ (((v_rev27 * (100 / 1 : Rat)) / v_rev26) - (100 / 1 : Rat)) ∧ (((v_rev27 * (100 / 1 : Rat)) / v_rev26) - (100 / 1 : Rat)) ≤ v_gr31 + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_rev_growth_fy27
theorem verify_rev_vs_consensus_gap : (v_gap64 - (1 / 20 : Rat) ≤ (((v_rev26 * (100 / 1 : Rat)) / v_cons26) - (100 / 1 : Rat)) ∧ (((v_rev26 * (100 / 1 : Rat)) / v_cons26) - (100 / 1 : Rat)) ≤ v_gap64 + (1 / 20 : Rat)) := by decide +kernel
#print axioms verify_rev_vs_consensus_gap
theorem reject_tam_growth_2025 : ¬ ((v_tamgr25 - (1 / 20 : Rat) ≤ (((v_tamG25 * (100 / 1 : Rat)) / v_tamG24) - (100 / 1 : Rat)) ∧ (((v_tamG25 * (100 / 1 : Rat)) / v_tamG24) - (100 / 1 : Rat)) ≤ v_tamgr25 + (1 / 20 : Rat))) := by decide +kernel
#print axioms reject_tam_growth_2025
theorem verify_tax_rate_fy26 : (v_taxr26 - (1 / 20 : Rat) ≤ (((v_pretax26 - v_np26) * (100 / 1 : Rat)) / v_pretax26) ∧ (((v_pretax26 - v_np26) * (100 / 1 : Rat)) / v_pretax26) ≤ v_taxr26 + (1 / 20 : Rat)) := by decide +kernel
#print axioms verify_tax_rate_fy26
theorem reject_upside_vs_52 : ¬ ((v_up52 - (1 / 2 : Rat) ≤ (((v_iv218 - v_px144) * (100 / 1 : Rat)) / v_px144) ∧ (((v_iv218 - v_px144) * (100 / 1 : Rat)) / v_px144) ≤ v_up52 + (1 / 2 : Rat))) := by decide +kernel
#print axioms reject_upside_vs_52
theorem verify_upside_vs_55 : (v_up55 - (1 / 2 : Rat) ≤ (((v_iv223 - v_px143) * (100 / 1 : Rat)) / v_px143) ∧ (((v_iv223 - v_px143) * (100 / 1 : Rat)) / v_px143) ≤ v_up55 + (1 / 2 : Rat)) := by decide +kernel
#print axioms verify_upside_vs_55
end sigma
end Fidelity
