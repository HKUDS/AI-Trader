import Std
-- 单位：价格/EPS 用美分；倍数用 1/100；增速用 1/100 百分点。
-- 源：p.1 EPS 表；p.6 实际值与指引；p.7 Q2 指引；p.3/p.4 现金流与股息；p.8/p.9 估值。

-- (1) p.1: FY27 Q2 1.95, Q3 2.12, Q4 2.37; FY28 Q1 2.57
def ntmEPS : Int := 195 + 212 + 237 + 257

theorem ntm_is_between_annual_bases : 831 < ntmEPS ∧ ntmEPS < 1105 := by decide

-- p.8: 231 目标价对应 25.67x；精确值落在 (25.63, 25.64)
theorem pt_multiple_band :
    2563 * ntmEPS < 100 * 23100 ∧ 100 * 23100 < 2564 * ntmEPS := by decide

-- 报告披露的 25.67 与精确值偏差 <1%（口径/舍入容差内）
theorem stated_multiple_within_1pct :
    100 * 23100 < 2567 * ntmEPS ∧ 2567 * ntmEPS < 101 * 23100 := by decide

-- 反例：若改用 FY27 8.31 或 FY28 11.05，倍数区间完全不同
theorem other_bases_rejected :
    2779 * 831 < 100 * 23100 ∧ 100 * 23100 < 2780 * 831 ∧
    2090 * 1105 < 100 * 23100 ∧ 100 * 23100 < 2091 * 1105 := by decide

theorem upside_5_to_6pct :
    105 * 21951 < 100 * 23100 ∧ 100 * 23100 < 106 * 21951 := by decide

-- (2) p.1/p.6: 0.81 -> 1.87 (同比), 1.62 -> 1.87 (环比)
theorem yoy_growth_130_to_131 :
    230 * 81 < 100 * 187 ∧ 100 * 187 < 231 * 81 := by decide

theorem qoq_growth_15_to_16 :
    115 * 162 < 100 * 187 ∧ 100 * 187 < 116 * 162 := by decide

-- 非舍入：任何显示为 0.81 的真值 p（单位 1/10 美分，p ≥ 805）都无法给出 140%
theorem yoy_140pct_impossible_under_display_rounding (p : Nat) (h : 805 ≤ p) :
    1870 * 100 < 240 * p :=
  Nat.lt_of_lt_of_le (by decide) (Nat.mul_le_mul_left 240 h)

theorem qoq_18pct_impossible_under_display_rounding (p : Nat) (h : 1615 ≤ p) :
    1870 * 100 < 118 * p :=
  Nat.lt_of_lt_of_le (by decide) (Nat.mul_le_mul_left 118 h)

-- p.9: 74.21% = 831/477 - 1 成立（该表自洽）
theorem f1_growth_74pct :
    74 * 477 < 100 * (831 - 477) ∧ 100 * (831 - 477) < 75 * 477 := by decide

-- (3) p.1/p.9: PEG 0.51 与 P/E F1 26.42、F1/F0 增速 74.21% 不可复算
theorem peg_recomputed_035_036 :
    35 * 7421 < 100 * 2642 ∧ 100 * 2642 < 36 * 7421 := by decide

theorem peg_implied_growth_about_51_8 :
    51 * 5180 ≤ 100 * 2642 ∧ 100 * 2642 < 51 * 5181 := by decide

theorem peg_gap_exceeds_20pp : 5180 + 2000 < 7421 := by decide

-- (4) p.3 25 美分/季 vs p.1 $0.04、p.9 0.02%（价格 219.51，p.1）
theorem new_yield_45_to_46bp :
    45 * 21951 < 10000 * 100 ∧ 10000 * 100 < 46 * 21951 := by decide

theorem stale_quote_rounds_to_2bp :
    21951 ≤ 10000 * 4 ∧ 10000 * 4 < 2 * 21951 := by decide

theorem new_yield_over_22x_disclosed : 22 * (10000 * 4) < 10000 * 100 := by decide

-- (5) p.6 收入 81.62/AR 40.71；p.7 指引 91；p.5/p.6 DSO 回到 mid-50s（取 55 天/91 天）
def arQ2 : Int := 5500
theorem arQ2_from_guide_and_dso : 91 * arQ2 = 9100 * 55 := by decide

theorem dso_drag_29_to_30pct_of_q1_fcf :
    29 * 4860 < 100 * (arQ2 - 4071) ∧ 100 * (arQ2 - 4071) < 30 * 4860 := by decide
