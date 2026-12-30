import Std

/- Zacks NVDA 报告，报告日 2024-05-24。
   单位：收入/费用 = 百万美元；毛利率 = 千分比；EPS = 美分；股价/目标价 = 美分。-/
namespace NVDA

def rev1  : Int := 26040   -- p1: Q1 FY25 实际 26,044
def gm1   : Int := 789     -- p6: 非GAAP 毛利率 78.9%
def opex1 : Int := 2500    -- p6: 非GAAP 营业费用 2.50 十亿
def rev2g : Int := 28000   -- p6: Q2 指引中值 28 十亿
def gm2g  : Int := 755     -- p6: 指引毛利率 75.5%
def opex2g: Int := 2800    -- p6: 指引营业费用 2.8 十亿
def eps1  : Int := 612     -- p1/p5: Q1 EPS 6.12
def eps2c : Int := 584     -- p1: Q2 FY25 一致预期 5.84
def rev2c : Int := 26236   -- p1: Q2 一致预期 26,236 (p6 记为 26.24 十亿)
def rev0  : Int := 22103   -- p1: Q4 FY24 实际 22,103

/-- 经营利润 ×1000（千分之一百万美元） -/
def oi (rev gm opex : Int) : Int := rev * gm - opex * 1000

-- 1. 报告自身的 Q1 经营利润可由 p6 三个数复现
theorem q1_oi_reproduced : oi rev1 gm1 opex1 = 18045560 := by decide  -- = 18.046 十亿 ≈ p6 的 18.06

-- 2. 指引区间与一致预期（p6: 28 十亿 +/-2%，即 ±560）
theorem band (r : Int) (h1 : 28000 - 560 ≤ r) (h2 : r ≤ 28000 + 560) :
    27440 ≤ r ∧ r ≤ 28560 := by omega

theorem consensus_below_band (r : Int) (h : 27440 ≤ r) : rev2c < r := by
  unfold rev2c; omega   -- 一致预期低于指引下界逾 1,204 百万

-- 3. 经营利润上升而一致预期 EPS 下降（p1 vs p6）
theorem q2_oi_above_q1 : oi rev1 gm1 opex1 < oi rev2g gm2g opex2g := by decide
theorem eps_path_falls  : eps2c < eps1 := by decide

theorem conversion_falls :
    eps2c * oi rev1 gm1 opex1 < eps1 * oi rev2g gm2g opex2g := by decide

/-- 若要维持 Q1 的"经营利润→EPS"转换率，Q2 EPS 至少须为 6.22 美元，
    而 p1 表内为 5.84 美元。 -/
theorem eps_floor (e : Int) (h : e ≤ 621) :
    e * oi rev1 gm1 opex1 < eps1 * oi rev2g gm2g opex2g := by
  have ha : oi rev1 gm1 opex1 = 18045560 := by decide
  have hb : eps1 * oi rev2g gm2g opex2g = 11224080000 := by decide
  rw [ha, hb]; omega

theorem eps_622_suffices :
    eps1 * oi rev2g gm2g opex2g ≤ 622 * oi rev1 gm1 opex1 := by decide

-- 4. p6 内部矛盾：上季度费用既环比 +13.2% 至 2.50 十亿，又占上季度收入 30.7%
theorem opex_prev_quarter_inconsistent (o : Int)
    (hg : 1132 * o ≤ 2500000 ∧ 2498869 ≤ 1132 * o)      -- o = ⌊2500/1.132⌋
    (hp : 1000 * o ≤ 6785621 ∧ 6784622 ≤ 1000 * o)      -- o = 30.7% × 22103 (p1)
    : False := by omega

theorem prior_opex_2208 : 1132 * 2208 ≤ 2500000 ∧ 2498869 ≤ 1132 * 2208 := by decide
theorem implied_ratio_under_10pct : 2208 * 1000 < 307 * 22103 := by decide  -- ≈9.99%，非 30.7%

-- 5. 目标价口径：$1,194 = 47.01x 前瞻 EPS (p7)
theorem pt_needs_eps (e : Int) (h : e ≤ 2539) : e * 4701 < 119400 * 100 := by omega
theorem pt_ok_at_2540 : 119400 * 100 ≤ 2540 * 4701 := by decide
theorem pt_not_from_F1 : 2482 * 4701 < 119400 * 100 := by decide   -- F1 EPS 24.82 (p1/p8) 不足
theorem pt_needs_48x : 2482 * 4810 < 119400 * 100 ∧ 119400 * 100 ≤ 2482 * 4811 := by decide

-- 6. 一致性检查：40.88x 与 47.01x 对应同一前瞻 EPS ≈ 25.39；F1 P/E 41.82 与 F1 EPS 相符
theorem ntm_eps_common :
    10379900 - 2539 * 4088 < 4088 ∧ 11940000 - 2539 * 4701 < 4701 := by decide
theorem f1_pe_consistent : 10379900 - 2482 * 4182 < 4182 := by decide

end NVDA
