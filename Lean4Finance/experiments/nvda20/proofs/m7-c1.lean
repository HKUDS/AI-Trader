import Std

-- 单位：金额 0.1 十亿美元；增长率 百分点。来源页码见注释。
-- 复利关系： t * 100^n = b * (100+r)^n

-- p7: 汽车 2.3B(FY2026) → 13.9B(FY2036), 声称 22% CAGR, 10 年
theorem auto_rhs_gt_stated : 139 * (100:Int)^10 < 23 * (122:Int)^10 := by decide

theorem auto_stated_inconsistent : ¬ (139 * (100:Int)^10 = 23 * (122:Int)^10) := by decide

theorem auto_model_value_168 :
    168 * (100:Int)^10 < 23 * (122:Int)^10 ∧ 23 * (122:Int)^10 < 169 * (100:Int)^10 := by decide

theorem auto_endpoint_too_low (t : Int) (h : t * (100:Int)^10 = 23 * (122:Int)^10) :
    139 < t := by
  have h1 : (100:Int)^10 = 100000000000000000000 := by decide
  have h2 : (122:Int)^10 = 730463141542791783424 := by decide
  have h3 : 23 * (730463141542791783424:Int) = 16800652255484211018752 := by decide
  rw [h1, h2] at h; rw [h3] at h; omega

-- p1/p2: Q4 68.1B, Q1 指引 78.0B, 声称增量 11B
theorem q1_increment : (780:Int) - 681 = 99 := by decide

theorem claim_11bn_not_met (q4 : Int) (h1 : 680 ≤ q4) (h2 : q4 ≤ 682) :
    (780:Int) - q4 ≤ 100 ∧ (780:Int) - q4 < 110 := by omega

-- p1: 同比 62/73/77% 加速；环比 681/570 与 780/681 比较
theorem seq_growth_decelerates : (780:Int) * 570 < 681 * 681 := by decide
theorem yoy_growth_accelerates : (62:Int) < 73 ∧ (73:Int) < 77 := by decide

-- p6/p15: FY2027 数据中心 324B / 总收入 348.72B；FY2026 215.938B, DC 194B
theorem dc_share_fy27 : 3240 * 100 > 3487 * 92 := by decide
theorem nondc_fy27 : 3487 - 3240 = 247 := by decide
theorem nondc_fy26_cap : 2159 - 1940 - 23 = 196 := by decide

-- p6: 游戏 10% 年增 → FY2030 >27B；基数 b 未披露
theorem gaming_base_ge_186 (b t : Int)
    (h : t * (100:Int)^4 = b * (110:Int)^4) (ht : 270 < t) : 186 ≤ b := by
  have h1 : (100:Int)^4 = 100000000 := by decide
  have h2 : (110:Int)^4 = 146410000 := by decide
  have h3 : 271 * (100000000:Int) = 27100000000 := by decide
  rw [h1, h2] at h; omega

theorem gaming_base_window (b : Int) (hb : 186 ≤ b) (hcap : b ≤ 196) :
    186 ≤ b ∧ b ≤ 196 := by omega

-- p16: DCF 阶段与每股价值（USD Mil / Bil 股）
theorem stage23_share : (2900972 + 1256614) * 100 > 5745082 * 70 := by decide
theorem stage_sum_off_by_one : 1587497 + 1256614 + 2900972 = 5745083 := by decide
theorem equity_bridge : 5745082 + 62556 - 8468 = 5799170 := by decide
theorem fv240_needs_fewer_shares : 240 * 24000 < 5799170 := by decide

-- p3/p21: 安全边际与 Price/FVE
theorem mos_ok : 240 * 50 = 120 * 100 ∧ 240 * 175 = 420 * 100 := by decide
theorem price_fve_081 : 24000 * 81 ≤ 19556 * 100 ∧ 19556 * 100 < 24000 * 82 := by decide
