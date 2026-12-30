import Std

-- 替换程序：本次会话未执行验证；目标与上文结论一致，仅修正常量与语法。
-- 变量（百万美元；百分比为整数百分位）。来源：p7 分部预测；p16 预测汇总；p1/p2 季度与指引；p3/p7/p21 估值锚。
def dcFY24 : Int := 47500
def dcFY25 : Int := 114000
def dcFY26 : Int := 177000
def dcFY27 : Int := 213000
def dcFY28 : Int := 240000
def revFY24 : Int := 60922
def revFY25 : Int := 130232
def revFY26 : Int := 195506
def revFY27 : Int := 235623
def ytdFY25 : Int := 91170
def q4guide : Int := 37500
def gameFY25 : Int := 12000
def gameFY29 : Int := 21000
def autoFY25 : Int := 1600
def opFY24 : Int := 32972
def opFY25 : Int := 81168
def opFY27 : Int := 149280

def p112_9 : Int := 112*112*112*112*112*112*112*112*112
def p100_9 : Int := 100*100*100*100*100*100*100*100*100
def p100_10 : Int := 100*100*100*100*100*100*100*100*100*100
def p1000_10 : Int := 1000*1000*1000*1000*1000*1000*1000*1000*1000*1000
def p110_5 : Int := 110*110*110*110*110
def p100_5 : Int := 100*100*100*100*100
def p131_10 : Int := 131*131*131*131*131*131*131*131*131*131
def p1205_10 : Int := 1205*1205*1205*1205*1205*1205*1205*1205*1205*1205
def p121_10 : Int := 121*121*121*121*121*121*121*121*121*121

-- 一般结论：复合增长对年度因子单调，故任何年度因子≤112的路径被 112^n 封顶。
theorem pow_mono {x y : Nat} (h : x ≤ y) (n : Nat) : x ^ n ≤ y ^ n := by
  induction n with
  | zero => exact Nat.le_refl 1
  | succ k ih => exact Nat.mul_le_mul ih h

theorem factor_bound {f : Nat} (hf : f ≤ 112) (n : Nat) : f ^ n ≤ 112 ^ n := pow_mono hf n

-- (1) p7：DC 分部路径（240→+5%→10%×5）FY34 约 406B > 由 130.232B 起 9 年 12% 得到的总收入约 361B。
theorem dc_fy34_above_12pct_total :
    dcFY28 * 105 * p110_5 * p100_9 > revFY25 * p112_9 * 100 * p100_5 := by decide

theorem table_above_constant_12pct :
    revFY26 > revFY25 * 112 / 100 ∧ revFY27 > revFY26 * 112 / 100 := by decide

-- (2) p7：31% 十年 CAGR（907B）不可达；分部路径给出 20.5%-21% 区间。
theorem decade_cagr_31pct_unreachable :
    revFY25 * p112_9 * 100 < revFY24 * p131_10 := by decide

theorem dc_only_decade_cagr_band :
    dcFY28 * 105 * p110_5 * p1000_10 > revFY24 * p1205_10 * 100 * p100_5 ∧
    dcFY28 * 105 * p110_5 * p100_10 < revFY24 * p121_10 * 100 * p100_5 := by decide

-- (3) p7：三年 23% 与 114→240 不符；28% 相符；逐年增速自洽。
theorem dc_cagr_23pct_inconsistent :
    dcFY28 * 1000000 > dcFY25 * 123 * 123 * 123 ∧
    dcFY28 * 1000000 > dcFY25 * 128 * 128 * 128 := by decide

theorem dc_growth_rates_ok :
    dcFY25 * 100 ≥ dcFY24 * 240 ∧ dcFY25 * 100 ≤ dcFY24 * 241 ∧
    dcFY26 * 100 ≥ dcFY25 * 155 ∧ dcFY26 * 100 ≤ dcFY25 * 157 ∧
    dcFY27 * 100 ≥ dcFY26 * 120 ∧ dcFY27 * 100 ≤ dcFY26 * 121 ∧
    dcFY28 * 100 ≥ dcFY27 * 112 ∧ dcFY28 * 100 ≤ dcFY27 * 114 := by decide

-- (4) p7/p8/p16：费用率须从 18.9% 降至 9.6%；费用率不变时 FY27 营业利润缺口 > 7B。
theorem opex_intensity_falls :
    (revFY24 * 73 / 100 - opFY24) * revFY25 > (revFY25 * 75 / 100 - opFY25) * revFY24 ∧
    (revFY25 * 75 / 100 - opFY25) * revFY27 > (revFY27 * 73 / 100 - opFY27) * revFY25 := by decide

theorem opex_and_revenue_growth_gap :
    revFY27 * 73 / 100 - opFY27 < (revFY25 * 75 / 100 - opFY25) * 138 / 100 ∧
    revFY27 > revFY25 * 180 / 100 := by decide

theorem margin_shortfall_if_opex_ratio_flat :
    opFY27 - (revFY27 * 73 / 100 - (revFY25 * 75 / 100 - opFY25) * revFY27 / revFY25) > 7000 := by decide

-- (5) p7：游戏 FY29 21B 需在 10% 复合之外另有 > 3B 的台阶。
theorem gaming_step_required :
    gameFY29 > gameFY25 * 110 * 110 * 110 * 110 / (100 * 100 * 100 * 100) ∧
    gameFY29 - gameFY25 * 110 * 110 * 110 * 110 / (100 * 100 * 100 * 100) > 3000 := by decide

-- (6) 通过项：估值交叉核验、Q4 隐含收入、分部残差。
theorem fv_crosschecks :
    13000 * 100 > 296 * 4390 ∧ 13000 * 100 < 296 * 4400 ∧
    13000 * 100 > 435 * 2980 ∧ 13000 * 100 < 435 * 2990 ∧
    13000 * 2453 / 100 < 320000 ∧ 13000 * 2453 / 100 > 310000 ∧
    13000 * 50 / 100 = 6500 ∧ 13000 * 175 / 100 = 22750 := by decide

theorem fy25_q4_implies_beat :
    revFY25 - ytdFY25 > q4guide ∧ revFY25 - ytdFY25 - q4guide < 2000 ∧
    revFY25 - ytdFY25 - q4guide > 1000 := by decide

theorem fy25_segment_residual :
    dcFY25 + gameFY25 + autoFY25 < revFY25 ∧
    revFY25 - dcFY25 - gameFY25 - autoFY25 < 3000 := by decide
