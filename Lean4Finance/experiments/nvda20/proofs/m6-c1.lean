import Std
-- 单位：USD 百万（除注明）。来源：Morningstar NVDA 报告，2025-11-20。
-- p.16 Discounted Cash Flow Valuation：PV I/II/III、Total Firm Value、Cash、Debt、Equity Value
def pv1 : Int := 1333435
def pv2 : Int := 1202677
def pv3 : Int := 2874674
def tfv : Int := 5410787
def cash : Int := 43210
def debt : Int := 8463
def eqv : Int := 5445534
-- p.6/p.16：DC 收入路径（十亿美元）与 FY2030 目标 500
-- p.7：GAAP 营业利润率自述区间 60% ± 5%
-- p.15：FY2027 Revenue 337,388；Operating Income 218,051（百万）
-- p.15：加权平均稀释股数 FY2030 = 23（十亿）；p.16：Projected Diluted Shares 24（十亿）
-- p.1/p.3：Last Price 186.52、Price/FVE 0.78、5-Star 120、1-Star 420

-- (1) 三阶段加总与披露的公司价值仅差 1（百万）——四舍五入，非矛盾
theorem stages_sum_off_by_one : pv1 + pv2 + pv3 + 1 = tfv := by decide

-- (2) 公司价值→股权价值桥精确成立
theorem equity_bridge : tfv + cash - debt = eqv := by decide

-- (3) 每股 $240 所需股数上限（百万股）：240·s ≤ 5,445,534 ⟹ s ≤ 22,689
theorem implied_shares_bound (s : Int) (h : 240 * s ≤ 5445534) : s ≤ 22689 := by omega

-- 列示的 24（十亿股）无法支撑 $240：240 × 24,000 > 股权价值
theorem shown_shares_insufficient : 240 * 24000 > 5445534 := by decide

-- 即便用 p.15 最低的预测期股数 23（十亿股），$240 仍不成立
theorem fy30_shares_insufficient : 240 * 23000 > 5445534 := by decide

-- 结论：$240 隐含股数 22.69B 低于报告自身任何预测年度股数（23–25B）
theorem implied_below_fy30 : 22689 < 23000 := by decide

-- (4) 终值集中度：Stage III ≥ 公司价值 53%，Stage II+III ≥ 75%（风险含义）
theorem stage3_over_half : 100 * pv3 ≥ 53 * tfv := by decide
theorem stages23_over_75pct : 100 * (pv2 + pv3) ≥ 75 * tfv := by decide

-- (5) 星级带与 Very High 不确定性规则（50% 折价 / 75% 溢价）一致
theorem star_bands : 120 * 2 = 240 ∧ 420 * 4 = 240 * 7 := by decide

-- (6) Price/FVE 0.78 与 186.52 / 240.00 相容（77%–78%）
theorem price_fv_078 : 77 * 24000 ≤ 100 * 18652 ∧ 100 * 18652 ≤ 78 * 24000 := by decide

-- (7) DC 增长链：310 ×1.23 ×1.15 ×1.14 = 499.88（十亿），与"500"在 1% 内一致
theorem dc_chain_fy30 : 310 * 123 * 115 * 114 = 499884300 := by decide
theorem dc_chain_close : 500000000 - 310 * 123 * 115 * 114 ≤ 5000000 := by decide

-- (8) FY2027 营业利润率 = 64.6%，落在自述 60%±5% 内
theorem opm_fy27_in_band :
    646 * 337388 ≤ 218051 * 1000 ∧ 218051 * 1000 < 647 * 337388 ∧ 646 ≤ 650 := by decide
