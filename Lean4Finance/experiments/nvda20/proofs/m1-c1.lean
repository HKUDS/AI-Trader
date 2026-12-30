import Std

-- ===== 模型 A：公允价值桥（p.1 FVE 200→300；p.6 DC CAGR 19%→30%；p.7 "over half"）=====
-- 变量（Int）：D = 旧预测 FY2028 数据中心收入；R_old, R_new = 旧/新 FY2028 总收入
-- V_old, V_new = 旧/新每股公允价值；比例估值 V = 2R（常数倍数，保持线性）
-- 取整区间：19%、30% 各 ±0.5pp ⇒ (1.30/1.19)^5 - 1 ∈ [0.4945, 0.6198]
theorem bridge_feasible :
    4945 * 81 ≤ 10000 * (150 - 100) ∧ 10000 * (150 - 100) ≤ 6198 * 81 := by decide

-- 必要性：+50% FVE 要求数据中心占 FY2028 收入 ≥ 81%
theorem dc_share_needed (D R_old R_new V_old V_new : Int)
    (h1 : 4945 * D ≤ 10000 * (R_new - R_old))
    (h2 : 10000 * (R_new - R_old) ≤ 6198 * D)
    (h3 : V_old = 2 * R_old) (h4 : V_new = 2 * R_new)
    (h5 : R_old = 100) (h6 : V_old = 200) (h7 : V_new = 300) :
    81 ≤ D := by omega

-- 反模型：数据中心占比 ≤60% 时，比例估值下 FVE ≤ 274 < 300
theorem uplift_insufficient_at_60pct (D R_old R_new V_old V_new : Int)
    (h2 : 10000 * (R_new - R_old) ≤ 6198 * D)
    (h3 : V_old = 2 * R_old) (h4 : V_new = 2 * R_new)
    (h5 : R_old = 100) (h6 : V_old = 200) (hD : D ≤ 60) :
    V_new ≤ 274 := by omega

-- p.7 "over half" 仅是下界：占比 51% 时 FVE ≤ 262
theorem uplift_insufficient_at_51pct (D R_old R_new V_old V_new : Int)
    (h2 : 10000 * (R_new - R_old) ≤ 6198 * D)
    (h3 : V_old = 2 * R_old) (h4 : V_new = 2 * R_new)
    (h5 : R_old = 100) (h6 : V_old = 200) (hD : D ≤ 51) :
    V_new ≤ 262 := by omega

-- ===== 模型 B：近期指引与 gaming（单位 0.01bn）=====
-- p.1-2: Q1 7.2bn, Q2 指引中值 11.0bn, +53% 环比, +64% 同比；p.11 上年 Q2 6.7bn
theorem q2_seq : 11000 ≤ 72 * 153 ∧ 72 * 153 ≤ 11100 := by decide
theorem q2_yoy : 164 * 67 ≤ 11000 ∧ 11000 ≤ 165 * 67 := by decide

-- p.1 Q1 FY24 gaming 2.2bn(同比-38%)；p.10/11 Q2-Q4 FY23 gaming 2.0/1.6/1.8bn
-- ⇒ FY23 gaming ∈ [869, 920]；p.6 FY24 +7% ⇒ FY24 ∈ [930, 984]；p.9 正常化季度 2.5bn
theorem gaming_avg_bound (q1 fy24 avg : Int)
    (hq : 215 ≤ q1 ∧ q1 ≤ 225) (hf : 930 ≤ fy24 ∧ fy24 ≤ 984)
    (h : 3 * avg = fy24 - q1) : 235 ≤ avg ∧ avg ≤ 256 := by omega

theorem gaming_spans_normalized : 235 ≤ 250 ∧ 250 ≤ 256 := by decide

-- ===== 模型 C：23% 总收入 CAGR vs p.16 表（49.4%/18.1%/18.3%）=====
-- 残差 1.23^5 / (1.4936·1.1814·1.1825) = 1.3489 ⇒ FY27-28 年均 ≈1.1614 < 1.1825
theorem cagr_residual_below_table :
    11614 * 11614 ≤ 134890000 ∧ 134890000 ≤ 11615 * 11615 ∧ 11615 < 11825 := by decide

-- ===== 模型 D：估值锚与评级算术 =====
-- p.6 "37 times"；p.16 EPS 8.13 = 20,083 / 2,469；p.3 星级价 465/180；p.20 High 档 55%/40%
theorem fve_eps_link : 30000 ≤ 37 * 813 ∧ 37 * 813 ≤ 30200 := by decide
theorem eps_consistent : 2469 * 813 ≤ 2008300 ∧ 2008300 ≤ 2469 * 814 := by decide
theorem star_bounds : 300 * 155 = 100 * 465 ∧ 300 * 60 = 100 * 180 := by decide
