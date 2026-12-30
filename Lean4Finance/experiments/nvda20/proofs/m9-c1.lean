import Std
/- NVDA 报告审计（2026-08-27）。单位：金额=百万美元，股价=美分，股数=百万股。 -/

-- p.15 三段现值与合计
theorem stage_sum : 2377467 + 1893351 + 2919504 = 7190322 := by decide
theorem firm_gap_is_rounding : 7190323 - 7190322 = 1 := by decide

-- p.15 权益桥：Firm + Cash - Debt ± OtherAdj
theorem bridge_pos : 7190323 + 62556 - 8468 + 5000 = 7249411 := by decide
theorem bridge_neg : 7190323 + 62556 - 8468 - 5000 = 7239411 := by decide
theorem gap_pos : 7249411 - 7029411 = 220000 := by decide
theorem gap_neg : 7239411 - 7029411 = 210000 := by decide
-- 任何 |adj| ≤ 5000 的调整都无法得到披露的 Equity Value
theorem bridge_never (adj : Int) (h1 : -5000 ≤ adj) (h2 : adj ≤ 5000) :
    7190323 + 62556 - 8468 + adj ≠ 7029411 := by omega

-- p.15：31000 美分/股 ⇒ 所需股数上限
theorem shares_for_310 (s : Int) (h : 31000 * s ≤ 100 * 7029411) : s ≤ 22676 := by omega
-- 任何 ≥ 24B 的股数下，权益价值都不足以支撑 310 美元/股
theorem at_24b_below_310 (s : Int) (hs : 24000 ≤ s) :
    100 * 7029411 < 31000 * s := by omega
-- p.3：市值 5078170 百万 ÷ 209.66 美元 ⇒ 股数 < 24221 百万
theorem mktcap_shares : 20966 * 24221 > 100 * 5078170 := by decide

-- p.3 + p.20：Very High 的 50%/75% 门槛（通过）
theorem five_star : 31000 * 50 = 15500 * 100 := by decide
theorem one_star : 31000 * 175 = 54250 * 100 := by decide
theorem price_fve_068 : 31000 * 676 ≤ 20966 * 1000 ∧ 20966 * 1000 < 31000 * 677 := by decide
theorem not_five_star : 20966 * 100 > 31000 * 50 := by decide

-- p.1/p.5/p.14：增速与复利（通过）
theorem fy28_70pct : 413 * 170 ≤ 707 * 100 := by decide
theorem dc_2031 : 672 * 115 * 115 * 108 = 959817600 := by decide
theorem dc_2031_round : 960000000 - 959817600 < 1000000 := by decide
theorem cagr36 : 216 * 136 * 136 * 136 * 136 * 136 ≤ 1015 * 100 * 100 * 100 * 100 * 100 := by decide
theorem cagr37 : 216 * 137 * 137 * 137 * 137 * 137 > 1015 * 100 * 100 * 100 * 100 * 100 := by decide
-- p.5："99%" 需 DC ≥ 386；194→385 实为 98.5%
theorem dc99_needs_386 : 194 * 199 > 385 * 100 ∧ 194 * 198 < 385 * 100 := by decide

-- p.5 vs p.2：>100GW × 80–100（十亿美元/GW）超出 3–4 万亿支出
theorem gw_exceeds_4T : 100 * 80 > 4000 ∧ 100 * 100 > 4000 := by decide
theorem fit_4T_needs_50gw : 80 * 50 = 4000 := by decide
theorem fit_3T_needs_37gw : 80 * 37 < 3000 ∧ 3000 < 80 * 38 := by decide
-- FY2031 DC 9600 亿在 80–100/GW 下仅对应 9.6–12GW
theorem dc960_needs_12gw : 80 * 12 = 960 ∧ 80 * 13 > 960 := by decide
theorem dc960_needs_10gw : 100 * 9 < 960 ∧ 960 < 100 * 10 := by decide
-- FY2028 DC 6720 亿隐含当年新增装机：40/GW ⇒ 16–17GW；100/GW ⇒ 6–7GW
theorem gw_fy28_at_40 : 40 * 16 < 672 ∧ 672 ≤ 40 * 17 := by decide
theorem gw_fy28_at_100 : 100 * 6 < 672 ∧ 672 ≤ 100 * 7 := by decide
