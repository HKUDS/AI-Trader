import Std

namespace NVDA

-- 单位：收入/现金流 百万美元；股价与 EPS 美分；倍数 1/100；增速 1/1000
-- p1: FY24 60,922A | FY25 101,044E | FY26 112,585E | Q4FY24 22,103A | EPS FY25 21.99, FY26 24.27
-- p1/p7: 股价 903.56；目标价 1,039；37.03x / 42.58x；子行业 39.24x；5 年中位 50.68x；市值 2,258.9B
-- p2/p5: Graphics 4,210(19%) | C&N 17,900(81%) | DC 18,400(83.3%)；Gaming 2,870 ProViz 416 Auto 281 OEM 90
-- p3/p6: FY24 OCF 28,090；FCF p3=11,220，p6 Q4=11,220 且 FY24=26,950；Q4 OCF 11,500；授权 22,440；Q4 回购 2,800
-- p6: Q1FY25 指引 24,000 / non-GAAP GM 77% / opex 2,500 / 其他 250 / 税率 17%
-- p3: 汽车 TAM 30,000 by 2025

-- p5: DC ⊆ C&N
theorem p5_conflict_1 (dc cn : Int) (h1 : dc = 18400) (h2 : cn = 17900) (h : dc ≤ cn) : False := by omega
theorem p5_conflict_2 (g dc r : Int) (h1 : g = 4210) (h2 : dc = 18400) (h3 : r = 22103)
    (h : g + dc ≤ r) : False := by omega
theorem p5_gap : (18400 : Int) - 17900 = 500 ∧ (4210 + 18400) - 22103 = 507 := by decide
theorem p5_segments_sum : (4210 : Int) + 17900 = 22110 ∧ (4210 + 17900) - 22103 = 7 := by decide
theorem q4_platform : (18400 : Int) + 2870 + 416 + 281 + 90 = 22057
    ∧ (833 : Int) + 130 + 21 + 13 + 3 = 1000 := by decide
theorem dc_base_swing_gt_1bn : (18400 : Int) * 257 ^ 3 - 17900 * 257 ^ 3 = 8487296500
    ∧ 1000 * 8000000 < 8487296500 := by decide

-- p3 vs p6 自由现金流
theorem fcf_conflict (a b : Int) (h1 : a = 11220) (h2 : b = 26950) (h : a = b) : False := by omega
theorem p6_capex_consistent : (28090 : Int) - 11500 - (26950 - 11220) = 860
    ∧ (28090 - 26950) - (11500 - 11220) = 860 := by decide
theorem p3_capex_implied : (28090 : Int) - 11220 = 16870 ∧ 16870 - 1140 = 15730 := by decide

-- p3 vs p6 回购授权（Q4 无新增授权）
theorem auth_conflict (a3 a4 bb : Int) (h1 : a3 = 22440) (h2 : a4 = 22440) (h3 : bb = 2800)
    (h : a4 + bb ≤ a3) : False := by omega

-- p1/p3 28.5% CAGR 与 FY26 估计
theorem fy26_growth_band : (101044 : Int) * 111 < 112585 * 100 ∧ 112585 * 100 < 101044 * 112 := by decide
theorem fy26_growth_permille : (101044 : Int) * 1114 < 112585 * 1000
    ∧ 112585 * 1000 < 101044 * 1115 := by decide
theorem fy27a_val : (60922 : Int) * 257 ^ 3 = 1034126154746 := by decide
theorem fy27b_val : (101044 : Int) * 257 ^ 2 = 6673855156 := by decide
theorem fy27a_growth_band : (112585 : Int) * 200 ^ 3 * 114 < 1034126154746 * 100
    ∧ 1034126154746 * 100 < 112585 * 200 ^ 3 * 115 := by decide
theorem fy27b_growth_band : (4503400000 : Int) * 148 < 6673855156 * 100
    ∧ 6673855156 * 100 < 4503400000 * 149 := by decide
theorem base_year_gap : (1034126154746 : Int) * 125 < 6673855156 * 200 * 100
    ∧ 6673855156 * 200 * 100 < 1034126154746 * 130 := by decide
theorem fy26_qtr_rounding : (27014 : Int) + 27677 + 28636 + 29259 = 112585 + 1 := by decide

-- p3/p5 双 CAGR 联立
theorem nondc_band (x : Int)
    (h1 : 832 * 1324 + 168 * x ≤ 1000 * 1285 + 168)
    (h2 : 1000 * 1285 - 168 ≤ 832 * 1324 + 168 * x) : 1091 ≤ x ∧ x ≤ 1092 := by omega
theorem nondc_band_rounding (x : Int)
    (h1 : 832 * 1324 + 168 * x ≤ 1000 * 1285 + 1000)
    (h2 : 1000 * 1285 - 1000 ≤ 832 * 1324 + 168 * x) : 1086 ≤ x ∧ x ≤ 1097 := by omega
theorem nondc_no_exact (x : Int) (h : 832 * 1324 + 168 * x = 1000 * 1285) : False := by omega

-- p1/p7 估值链
theorem implied_eps_pt : (4258 : Int) * 2440 ≤ 1039 * 10000 ∧ 1039 * 10000 < 4258 * 2441 := by decide
theorem implied_eps_px : (3703 : Int) * 2440 ≤ 90356 * 100 ∧ 90356 * 100 < 3703 * 2441 := by decide
theorem pure_rerating : (3703 : Int) * 103900 - 4258 * 90356 = 5852
    ∧ 5852 * 10000 < 3703 * 103900 := by decide
theorem prem_vs_industry : (3924 : Int) * 108 < 4258 * 100 ∧ 4258 * 100 < 3924 * 109 := by decide
theorem vs_5y_median : (5068 : Int) * 80 < 4258 * 100 ∧ 4258 * 100 < 5068 * 85 := by decide
theorem pt_if_fy26_eps : (1039 : Int) * 10000 - 4258 * 2427 = 55834 := by decide
theorem pe_f1_check : (4109 : Int) * 2199 - 90356 * 100 = 91 := by decide
theorem ps_implies_fy24 : (3708 : Int) * 60919 ≤ 2258900 * 100
    ∧ 2258900 * 100 < 3708 * 60920 := by decide

-- p1/p7 目标价期限：12 个月后的前瞻 EPS
theorem horizon_eps_blend : (536 : Int) + 554 + 575 + 580 = 2245 := by decide
theorem pt_at_horizon : (4258 : Int) * 2245 < 1039 * 10000 := by decide
theorem unchanged_multiple_px : (3703 : Int) * 2245 * 100 > 92 * 90356 * 100
    ∧ (3703 : Int) * 2245 * 100 < 93 * 90356 * 100 := by decide
theorem required_multiple_horizon : (4628 : Int) * 2245 ≤ 1039 * 10000
    ∧ 1039 * 10000 < 4629 * 2245 := by decide
theorem required_rerating : (3703 : Int) * 124 < 4628 * 100 ∧ 4628 * 100 < 3703 * 125 := by decide

-- p1/p6 指引与 Q1 估计
theorem shares_exact : (90356 : Int) * 25 = 2258900 := by decide
theorem guidance_net : (24000 : Int) * 77 - 2500 * 100 + 250 * 100 = 1623000 := by decide
theorem guidance_eps_bracket : (535 : Int) * 2500 * 100 < 1623000 * 83
    ∧ 1623000 * 83 < 539 * 2500 * 100 := by decide

-- p3/p5 汽车
theorem auto_immaterial : (281 : Int) * 4 < 3000 ∧ (3000 : Int) * 100 < 3 * 129266 := by decide

end NVDA
