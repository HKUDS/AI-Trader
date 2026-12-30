import Std

/- NVDA 报告 p.1 (Nov. 17, 2023). 单位: 价格=美分; EPS=0.001 USD; 收入=0.01B;
   市值/净利=0.01B; 倍数=0.01; PEG=0.0001. 全部为报告字面数值. -/

-- 目标价相对现价: +29%~+30% (p.1 Price 494.88 / Price Target 641.88)
theorem target_premium :
    129 * 49488 ≤ 100 * 64188 ∧ 100 * 64188 < 130 * 49488 := by omega

-- 目标价高于 52 周高点 27%~28% (p.1 52 Week High 502.66)
theorem target_above_52whigh :
    127 * 50266 ≤ 100 * 64188 ∧ 100 * 64188 < 128 * 50266 := by omega

-- 通过: Forward P/E 45.22 与 494.88/FY24E 10.94 相容 (p.1 P/E Forward)
theorem fwd_pe_ok : 45 * 1094 ≤ 49488 ∧ 49488 < 46 * 1094 := by omega

-- 通过: TTM P/E 119.54 与 494.88/TTM 4.14 相容 (p.1 PE Ratio, EPS Diluted TTM)
theorem ttm_pe_ok : 119 * 414 ≤ 49488 ∧ 49488 < 120 * 414 := by omega

-- 目标价隐含 58~59× FY24E EPS (p.1 Price Target / Estimates 2024 EPS)
theorem target_mult_fy24 : 58 * 1094 ≤ 64188 ∧ 64188 < 59 * 1094 := by omega

-- 目标价隐含 38~39× FY25E EPS (p.1 Estimates 2025 EPS 16.83)
theorem target_mult_fy25 : 38 * 1683 ≤ 64188 ∧ 64188 < 39 * 1683 := by omega

-- 目标价介于 45×FY24E 与 45×FY25E 之间: 期限选择而非倍数扩张
theorem target_between_45x : 45 * 1094 < 64188 ∧ 64188 < 45 * 1683 := by omega

-- FY25 末季隐含收入 18.28B, 低于 FY25 Q3 20.92B 且低于 FY24 Q4 18.47B
theorem fy25_q4_rev :
    7995 - (1972 + 2103 + 2092) = 1828 ∧ 1828 < 2092 ∧ 1828 < 1847 := by omega

-- 该环比降幅落在 12.5%~13.0%
theorem fy25_q4_rev_drop :
    8700 * 2092 < 10000 * 1828 ∧ 10000 * 1828 < 8750 * 2092 := by omega

-- FY25 末季隐含 EPS 3.894, 低于 FY25 Q3 4.381 且低于 FY24 Q4 3.915
theorem fy25_q4_eps :
    16830 - (4132 + 4423 + 4381) = 3894 ∧ 3894 < 4381 ∧ 3894 < 3915 := by omega

-- EPS/收入比逐年上升: TTM<2024<2025<2026 (隐含净利率连续扩张)
theorem margin_chain :
    414 * 5435 < 1094 * 3268 ∧ 1094 * 7995 < 1683 * 5435
      ∧ 1683 * 9703 < 2078 * 7995 := by omega

-- PEG 0.0855 与 P/E Fwd 45.22 隐含增长率 528.8%~528.9%, 超过最高披露增速 164.3%
theorem peg_implied_g :
    855 * 5288 < 4522 * 1000 ∧ 4522 * 1000 < 855 * 5289
      ∧ 855 * 1643 < 4522 * 1000 := by omega

-- 通过: 市值口径股数 (1222B/494.88) 与净利口径 (10.32B/4.14) 相差不足 1%
theorem share_count_ok :
    122200 * 4140 < 10320 * 49488
      ∧ 99 * (10320 * 49488) ≤ 100 * (122200 * 4140) := by omega

-- 通过: EV/Revenue 37.21 ÷ EV/EBIT 107.13 反推 EBIT 利润率 34.73%~34.74%
theorem ebit_margin_ok :
    10713 * 3473 < 3721 * 10000 ∧ 3721 * 10000 < 10713 * 3474 := by omega
