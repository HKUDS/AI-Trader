import Std

-- 页1: 目标 195-215, DCF 206.92, 正文现价 208.21, Price Data 201.54
theorem dcf_down_62bp :
    129 * 10000 ≤ 62 * 20821 ∧ 62 * 20821 < 130 * 10000 := by decide
theorem mid_not_62bp : 20500 < 20821 ∧ 20154 < 20500 := by decide
-- 页1: 市值 5,061B ÷ 24.3B 股 (单位 0.01$ × 0.1B = 0.001B$)
theorem mcap_implies_208 : 20821 * 243 ≤ 5061000 ∧ 5061000 ≤ 20821 * 243 + 5000 := by decide
theorem mcap_not_201 : 20154 * 243 + 100000 < 5061000 := by decide

-- 页2: EPS 水平(美分)与其增速行
theorem eps26_not_117 : 490 * 100 < 294 * 217 := by decide
theorem eps27_not_117 : 828 * 100 < 490 * 217 := by decide
theorem eps28_falls : 823 < 828 := by decide
-- 页2/6: 2026E EPS 4.90 vs Q4 FY2026 EPS 1.76 年化
theorem eps26e_below_q4_runrate : 490 < 176 * 4 := by decide

-- 页2/3: 2026E 收入构建 (单位 0.01B$)
theorem rev26_build : 19345 * 150 + 2245 * 120 = 3171150 := by decide

-- 页3/4: ROIC 342.1%, NOPLAT 率 58.4%, 周转 3.0x, IC 38.4B, 收入 215.9B
theorem roic_vs_turnover : 584 * 3 < 3421 := by decide
theorem implied_turnover : 584 * 58 < 3421 * 10 ∧ 3421 * 10 < 584 * 59 := by decide
theorem rev_over_ic : 3840 * 5 < 21590 ∧ 21590 < 3840 * 6 := by decide

-- 页4: IC 38.4B→320.9B, 收入 215.9B→1530.4B; NOPLAT2032 ≈ 0.584×1530.4
theorem intensity_rises : 384 * 15304 < 3209 * 2159 := by decide
theorem capint_85_too_low : 85 * 8938 < 2825 * 1000 := by decide

-- 页3: 终值 ROIC 279.2% ⇒ 隐含 NOPLAT 率 (千分比交叉相乘)
theorem terminal_margin_geq_584 : 584 * 15304 < 2792 * 3209 := by decide
theorem terminal_margin_lt_586 : 2792 * 3209 < 586 * 15304 := by decide

-- 页7/8: FCF 170.0B/317.2B 与 882.6B/1530.4B
theorem fcf_margin_rises : 1700 * 15304 < 8826 * 3172 := by decide

-- 页1/5: 经营利润率 60.38% vs 博通 65%
theorem nvda_opm_below_avgo : 6038 < 6500 := by decide

-- 页1: 成本 186.50 → 206.92, 9 年, 累计 10.95%
theorem cagr_band :
    1011 ^ 9 * 18650 < 20692 * 1000 ^ 9 ∧ 20692 * 1000 ^ 9 < 1012 ^ 9 * 18650 := by decide

-- 一般结论
theorem mul_mono {a b c d : Nat} (h1 : a ≤ b) (h2 : c ≤ d) : a * c ≤ b * d :=
  Nat.mul_le_mul h1 h2

-- 利润率不升且资本强度不降 ⇒ ROIC 不升 (ROIC = m·R/I)
theorem roic_not_rise (m1 m2 R1 R2 I1 I2 : Nat)
    (hm : m2 ≤ m1) (hi : R2 * I1 ≤ R1 * I2) :
    m2 * (R2 * I1) ≤ m1 * (R1 * I2) := by
  have h1 : m2 * (R2 * I1) ≤ m1 * (R2 * I1) := Nat.mul_le_mul hm (Nat.le_refl _)
  have h2 : m1 * (R2 * I1) ≤ m1 * (R1 * I2) := Nat.mul_le_mul (Nat.le_refl _) hi
  exact Nat.le_trans h1 h2

-- A 增速 ≥ B 增速 ⇒ A 占比不降
theorem share_monotone (A B a b : Nat) (h : b ≤ a) :
    A * (1 + b) * B ≤ A * (1 + a) * B := by
  have h1 : A * (1 + b) ≤ A * (1 + a) := Nat.mul_le_mul (Nat.le_refl A) (by omega)
  exact Nat.mul_le_mul h1 (Nat.le_refl B)

-- EPS 下降且股数不变 ⇒ 净利润下降
theorem ni_falls (e1 e2 s : Nat) (h : e2 < e1) (hs : 0 < s) : e2 * s < e1 * s :=
  Nat.mul_lt_mul_of_pos_right h hs
