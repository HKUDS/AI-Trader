import ResearchCore.InvestmentChain
import ResearchCore.ForecastRules
import ResearchExtensions.ForwardMultiple

/-!
# 审计对象：Zacks《NVIDIA Corporation (NVDA)》, 报告日期 2025-01-07
来源在范围内（美股公司研究，含估值倍数与目标价）。本文件只陈述待证命题；
证明留给后续片段。所有数值保持原印刷单位、日期与舍入。
-/

set_option autoImplicit false

namespace AuditNVDA.Zacks20250107
open ResearchCore.Finance
open ResearchCore.ForecastRules
open ResearchCore.InvestmentChain
open ResearchExtensions.ForwardMultiple

def qsum : List ℚ → ℚ
  | [] => 0
  | x :: xs => x + qsum xs

/-! ## A. 表格内部加总（百万美元；每股美元） -/

-- @source 105,106,107,108,109,146
def fy26SalesQuarters : List ℚ := [37982, 42581, 46150, 49114]
-- 四个季度合计 175,827 与印刷年度 175,826 不等；脚注已声明季度未必相加。
def fy26SalesSumMismatch : Prop := qsum fy26SalesQuarters ≠ 175826

-- @source 129,130,131,132,133,146
def fy26EpsQuarters : List ℚ := [87/100, 96/100, 104/100, 111/100]
def fy26EpsSumMismatch : Prop := qsum fy26EpsQuarters ≠ 399/100

-- @source 111,112,113,114,115
def fy25SalesSumMatches : Prop := qsum [26044, 30040, 35082, 37506] = 128672
-- @source 135,136,137,138,139
def fy25EpsSumMatches : Prop := qsum [61/100, 68/100, 81/100, 83/100] = 293/100
-- @source 141,142,143,144,145
def fy24EpsSumMatches : Prop := qsum [11/100, 27/100, 40/100, 52/100] = 130/100

/-! ## B. 已披露历史增长（十亿美元原印刷值；126% 印至整数，容差半单位 0.5） -/

-- @source 202,203,121
def fy24RevenueGrowthWithinPrint : Prop :=
  Within (growthPercent (2697/100) (6092/100)) 126 (1/2)
def fy24RevenueMatchesTable : Prop := (6092/100) = 60922/1000

/-! ## C. 目标价与现价是否共用同一前瞻 EPS -/

def spot : ℚ := 14943/100          -- 美元/股，2025-01-06
def targetPrice : ℚ := 157          -- 美元/股，6-12 个月
def ftmMultipleSpot : ℚ := 3658/100
def ftmMultipleTarget : ℚ := 3841/100

-- @source 1,2,420,423
def TargetAndSpotShareOneForwardEps : Prop :=
  ∃ e : ℚ, CommonForwardEps spot targetPrice ftmMultipleSpot ftmMultipleTarget e
-- @source 1,2,420,423
def CrossMultipleMismatch : Prop :=
  spot * ftmMultipleTarget ≠ targetPrice * ftmMultipleSpot
def NoCommonForwardEps : Prop :=
  CrossMultipleMismatch → ¬ TargetAndSpotShareOneForwardEps

/-- 印刷精度：价格与倍数均印至 0.01，故半单位 1/200。
    由此推出各自隐含 EPS 区间，可检验区间是否相交。 -/
def withinPrint (v printed : ℚ) : Prop := |v - printed| ≤ 1/200
def epsBandLo (p m : ℚ) : ℚ := (p - 1/200) / (m + 1/200)
def epsBandHi (p m : ℚ) : ℚ := (p + 1/200) / (m - 1/200)

-- @source 1,2,420,423
def FtmEpsBandsDisjoint : Prop :=
  epsBandHi spot ftmMultipleSpot < epsBandLo targetPrice ftmMultipleTarget
-- @source 1,2,420,423
def CommonFtmEpsWithinPrint : Prop :=
  ∃ e m₁ m₂ : ℚ, 0 < e ∧ withinPrint m₁ ftmMultipleSpot ∧ withinPrint m₂ ftmMultipleTarget ∧
    withinPrint (m₁ * e) spot ∧ withinPrint (m₂ * e) targetPrice
def NoCommonFtmEpsWithinPrint : Prop :=
  FtmEpsBandsDisjoint → ¬ CommonFtmEpsWithinPrint

/-! ## D. “F1”标签在第 1 页与第 9 页指向不同财年 -/

-- @source 88,89,133,139,453,454,466,467
def peF1 : ℚ := 51
def multipleOf (price eps : ℚ) : ℚ := price / eps
def PEF1Consistent (eps : ℚ) : Prop := Within (multipleOf spot eps) peF1 (1/5)

def F1MapsToFY25NotFY26 : Prop :=
  PEF1Consistent (293/100) ∧ ¬ PEF1Consistent (399/100)

-- @source 145,139,465,466,467
def F1GrowthMatchesFY25OverFY24 : Prop :=
  Within (growthPercent (130/100) (293/100)) (12538/100) (1/100)
def F1GrowthInconsistentWithFY26 : Prop :=
  ¬ Within (growthPercent (293/100) (399/100)) (12538/100) (1/100)
-- @source 121,115,482,483
def F1SalesGrowthMatchesFY25OverFY24 : Prop :=
  Within (growthPercent 60922 128672) (11120/100) (1/100)

/-! ## E. PEG：印刷 P/E 与印刷增长率无法重现 PEG -/

-- @source 90,91,447,448,466,467
def pegF1 : ℚ := 7/10
def PegNotReproducedByPrintedGrowth : Prop :=
  ¬ Within (peF1 / (12538/100)) pegF1 (1/100)
/- 第 1 页 0.7 与第 9 页 0.68 在各自舍入下相容，故不构成矛盾；
   PEG 所用增长率口径未披露，属未决。 -/

/-! ## F. 债务口径 -/

-- @source 247,248,373,459,460,474,475
def DebtCapitalPage3 : ℚ := 16/100
def DebtCapitalPage9 : ℚ := 1138/10000
def DebtCapitalFiguresDisagree : Prop :=
  ¬ Within DebtCapitalPage3 DebtCapitalPage9 (1/1000)
def DebtCapitalConsistentWithDE : Prop :=
  ∃ d : ℚ, |d - 13/100| ≤ 1/200 ∧ 100 * d / (1 + d) = DebtCapitalPage9

/-! ## G. 第三财季分部与终端市场对账（百万美元） -/

def printTolMn : ℚ := 15   -- 三个各印至 0.01 十亿美元的量，合计舍入带

-- @source 312,320,321,325,326
def q3TotalPrinted : ℚ := 35080
def SegmentSumWithinPrint : Prop := Within (4050 + 31040) q3TotalPrinted printTolMn

-- @source 328,329,335,338,341,344
def PlatformResidual : ℚ := q3TotalPrinted - (30770 + 3280 + 454 + 346 + 97)
def PlatformResidualExceedsPrint : Prop := printTolMn < PlatformResidual
def PlatformSharesSum : ℚ := 877/10 + 93/10 + 14/10 + 12/10 + 3/10
def PlatformSharesDoNotSumTo100 : Prop := PlatformSharesSum ≠ 100
/- 残差 133 百万美元可能来自未列示平台，本文件不判定其为错误。 -/

/-! ## H. 利润率桥（百分点，原印刷值） -/

-- @source 347,349,351,353,354
def OpMarginBridgeCurrent : Prop := (75 - 87/10) = 663/10
def OpMarginBridgePriorYear : Prop := (75 - 112/10) = 638/10
-- @source 312,347,349,352
def Q3OpIncomeBridge : Prop := Within (35080 * (75/100) - 3050) 23270 printTolMn
def Q3OpexRatio : Prop := Within (ratioPercent 35080 3050) (87/10) (1/10)

/-! ## I. 评级、基准与期限 -/

-- @source 416,417,418,419,423,768
def SixMonthRelativeToSubIndustry : Prop := relativeBuy (166/10) (88/10)
def SixMonthRelativeToSP500 : Prop := relativeBuy (166/10) (68/10)
def TwelveMonthRelativeToSP500 : Prop := relativeBuy (1861/10) 26
def RatingBenchmarkSensitive : Prop :=
  relativeBuy (166/10) (88/10) ∧ ¬ relativeBuy (166/10) (166/10)

-- @source 1,2,3,70,71,423
def targetTotalReturn : ℚ := totalReturn targetPrice spot (4/100)
/- buyCriterion 的 10/15 门槛是库默认值，报告未给出任何买入门槛；
   此处只用其“期限非 12 个月即拒绝”的门控。 -/
def RatingHorizonUnresolved : Prop := buyCriterion .large 6 targetTotalReturn = none

-- @source 70,71,440,441
def DividendYieldConsistent : Prop :=
  Within (ratioPercent spot (4/100)) 0 (1/20) ∧
  Within (ratioPercent spot (4/100)) (3/100) (1/200)

/-! ## J. CAGR 主张与未披露端点 -/

-- @source 44,115,121,109
def cagrClaim (start finish : ℚ) (years : ℕ) : Prop :=
  CompoundBand start finish years (505/1000) (505/1000)
def PrintedFY26GrowthBelowClaim : Prop := growthPercent 128672 175826 < 505/10
def FY27FromFY25Base : ℚ := 128672 * (1 + 505/1000)^2
def FY27FromFY24Base : ℚ := 60922 * (1 + 505/1000)^3
def CagrBaseReadingMatters : Prop := FY27FromFY24Base < FY27FromFY25Base
-- @source 229,230
def DataCenterCagrClaim (dcStart dcFinish : ℚ) (years : ℕ) : Prop :=
  CompoundBand dcStart dcFinish years (579/1000) (579/1000)

/-! ## K. 现金流与回购授权（十亿美元） -/

-- @source 254
def FY24ShareholderReturnSum : Prop := Within (395/1000 + 953/100) (993/100) (1/100)
-- @source 377,380,381
def BuybackAuthorizationBridge : Prop := 575/10 - 465/10 = 11

/-! ## L. 其他倍数交叉检验 -/

-- @source 87,366,1
def TTMMultipleSurvivesPrint : Prop :=
  ¬ Within ((262/100) * (571/10)) spot (262/2000)

/-! ## M. 主要缺口（不填补）
* 36.58X / 38.41X 所依据的前瞻 12 个月 EPS 未披露，其起止窗口未知。
* FY2027 收入与 EPS 未列示，50.5% CAGR 无法与模型核对。
* 数据中心收入序列缺失，57.9% CAGR 无起止值。
* 未披露股数与股数口径（基本/稀释），EPS 与净利、目标价之间无法闭合。
* 未披露任何买入/持有/卖出门槛，Neutral 不可由本文数字重现。
* 第 10 页“Analyst Earnings Model”在证据中无数值。
* 现金 34.8→38.4 十亿美元与第三季度经营现金流、回购、股息不自成桥，缺其他科目。
-/

end AuditNVDA.Zacks20250107

namespace AuditNVDA.Zacks20250107
open ResearchCore.Finance
open ResearchCore.ForecastRules
open ResearchCore.InvestmentChain
open ResearchExtensions.ForwardMultiple

/-! ### Helpers (exact rational arithmetic; no extra premises) -/

-- Closed numeric goals: try norm_num first, then kernel decision, then simp+norm_num.
macro "qclose" : tactic =>
  `(tactic| first | (norm_num; done) | (decide; done) | (simp; norm_num; done))

private theorem within_iff {a d t : ℚ} : Within a d t ↔ d - t ≤ a ∧ a ≤ d + t := by
  unfold Within
  rw [abs_le]
  constructor
  · intro h
    exact ⟨by linarith [h.1], by linarith [h.2]⟩
  · intro h
    exact ⟨by linarith [h.1], by linarith [h.2]⟩

private theorem not_within_left {a d t : ℚ} (h : a < d - t) : ¬ Within a d t := by
  intro hw
  have hh : -(t) ≤ a - d := (abs_le.mp (show |a - d| ≤ t from hw)).1
  linarith

private theorem not_within_right {a d t : ℚ} (h : d + t < a) : ¬ Within a d t := by
  intro hw
  have hh : a - d ≤ t := (abs_le.mp (show |a - d| ≤ t from hw)).2
  linarith

/-! ## A. 表格内部加总 -/

-- 37982+42581+46150+49114 = 175827, 印刷年度为 175826.
theorem fy26SalesSumMismatch_thm : fy26SalesSumMismatch := by
  unfold fy26SalesSumMismatch fy26SalesQuarters
  simp only [qsum]
  qclose

-- 0.87+0.96+1.04+1.11 = 3.98 ≠ 3.99.
theorem fy26EpsSumMismatch_thm : fy26EpsSumMismatch := by
  unfold fy26EpsSumMismatch fy26EpsQuarters
  simp only [qsum]
  qclose

theorem fy25SalesSumMatches_thm : fy25SalesSumMatches := by
  unfold fy25SalesSumMatches
  simp only [qsum]
  qclose

theorem fy25EpsSumMatches_thm : fy25EpsSumMatches := by
  unfold fy25EpsSumMatches
  simp only [qsum]
  qclose

theorem fy24EpsSumMatches_thm : fy24EpsSumMatches := by
  unfold fy24EpsSumMatches
  simp only [qsum]
  qclose

/-! ## B. 已披露历史增长 -/

-- 100*(60.92/26.97 - 1) ≈ 125.88, 印刷 126, 容差 0.5.
theorem fy24RevenueGrowthWithinPrint_thm : fy24RevenueGrowthWithinPrint := by
  unfold fy24RevenueGrowthWithinPrint
  rw [within_iff]
  unfold growthPercent
  constructor <;> qclose

-- 该等式为假：6092/100 = 60.92 < 60.922 = 60922/1000.
-- 未标注除法被推断为 Nat.div：6092/100 = 60 = 60922/1000，故原命题实际为真。
-- 作为财务模型这是错误口径（应读作 60.92 与 60.922），此处只按内核实际类型判定。
theorem fy24RevenueMatchesTable_thm : fy24RevenueMatchesTable := by
  unfold fy24RevenueMatchesTable; decide

/-! ## C. 目标价与现价是否共用同一前瞻 EPS -/

-- 149.43*38.41 = 5739.6063 < 5743.06 = 157*36.58.
theorem CrossMultipleMismatch_thm : CrossMultipleMismatch := by
  unfold CrossMultipleMismatch
  have hlt : spot * ftmMultipleTarget < targetPrice * ftmMultipleSpot := by
    unfold spot targetPrice ftmMultipleSpot ftmMultipleTarget
    qclose
  intro h
  linarith

-- 由库内定理 no_common_eps_of_cross_ne：交叉恒等式失败即无公共前瞻 EPS.
theorem TargetAndSpotShareOneForwardEps_not : ¬ TargetAndSpotShareOneForwardEps := by
  rintro ⟨e, he⟩
  have hne : spot * ftmMultipleTarget ≠ targetPrice * ftmMultipleSpot := CrossMultipleMismatch_thm
  exact no_common_eps_of_cross_ne hne he

theorem NoCommonForwardEps_thm : NoCommonForwardEps := by
  unfold NoCommonForwardEps
  intro _ h
  exact TargetAndSpotShareOneForwardEps_not h

-- 隐含 EPS 区间：(149.435)/(36.575) ≈ 4.08571 < 4.08681 ≈ (156.995)/(38.415).
theorem FtmEpsBandsDisjoint_thm : FtmEpsBandsDisjoint := by
  unfold FtmEpsBandsDisjoint epsBandHi epsBandLo spot targetPrice ftmMultipleSpot ftmMultipleTarget
  qclose

-- 印刷带内不存在公共 EPS：e ≤ epsBandHi spot 与 epsBandLo target ≤ e 矛盾.
private theorem no_common_within_print : ¬ CommonFtmEpsWithinPrint := by
  rintro ⟨e, m₁, m₂, he, h1, h2, h3, h4⟩
  simp only [withinPrint, ftmMultipleSpot, ftmMultipleTarget, spot, targetPrice] at h1 h2 h3 h4
  have a1 := abs_le.mp h1
  have a2 := abs_le.mp h2
  have a3 := abs_le.mp h3
  have a4 := abs_le.mp h4
  have hlo : 3658 / 100 - 1 / 200 ≤ m₁ := by linarith [a1.1]
  have hm2 : m₂ ≤ 3841 / 100 + 1 / 200 := by linarith [a2.2]
  have hp : m₁ * e ≤ 14943 / 100 + 1 / 200 := by linarith [a3.2]
  have hq : 157 - 1 / 200 ≤ m₂ * e := by linarith [a4.1]
  have stepA : e * (3658 / 100 - 1 / 200) ≤ 14943 / 100 + 1 / 200 := by
    calc e * (3658 / 100 - 1 / 200) ≤ e * m₁ := mul_le_mul_of_nonneg_left hlo (le_of_lt he)
      _ = m₁ * e := mul_comm e m₁
      _ ≤ 14943 / 100 + 1 / 200 := hp
  have stepB : 157 - 1 / 200 ≤ e * (3841 / 100 + 1 / 200) := by
    calc 157 - 1 / 200 ≤ m₂ * e := hq
      _ = e * m₂ := mul_comm m₂ e
      _ ≤ e * (3841 / 100 + 1 / 200) := mul_le_mul_of_nonneg_left hm2 (le_of_lt he)
  have ub : e ≤ (14943 / 100 + 1 / 200) / (3658 / 100 - 1 / 200) :=
    (le_div_iff₀ (by qclose : (0 : ℚ) < 3658 / 100 - 1 / 200)).mpr stepA
  have lb : (157 - 1 / 200) / (3841 / 100 + 1 / 200) ≤ e :=
    (div_le_iff₀ (by qclose : (0 : ℚ) < 3841 / 100 + 1 / 200)).mpr stepB
  have hd : ((14943 : ℚ) / 100 + 1 / 200) / (3658 / 100 - 1 / 200) <
      (157 - 1 / 200) / (3841 / 100 + 1 / 200) := by
    norm_num
  linarith

-- 该存在命题为假（区间不相交）.
theorem CommonFtmEpsWithinPrint_not : ¬ CommonFtmEpsWithinPrint := no_common_within_print

theorem NoCommonFtmEpsWithinPrint_thm : NoCommonFtmEpsWithinPrint := by
  unfold NoCommonFtmEpsWithinPrint
  intro _ h
  exact no_common_within_print h

/-! ## D. “F1” 标签 -/

theorem F1MapsToFY25NotFY26_thm : F1MapsToFY25NotFY26 := by
  unfold F1MapsToFY25NotFY26
  constructor
  · unfold PEF1Consistent
    rw [within_iff]
    unfold multipleOf spot peF1
    constructor <;> qclose
  · unfold PEF1Consistent
    apply not_within_left
    unfold multipleOf spot peF1
    qclose

-- 100*(2.93/1.30 - 1) ≈ 125.3846，印刷 125.38，容差 0.01.
theorem F1GrowthMatchesFY25OverFY24_thm : F1GrowthMatchesFY25OverFY24 := by
  unfold F1GrowthMatchesFY25OverFY24
  rw [within_iff]
  unfold growthPercent
  constructor <;> qclose

-- 100*(3.99/2.93 - 1) ≈ 36.18，远小于 125.37.
theorem F1GrowthInconsistentWithFY26_thm : F1GrowthInconsistentWithFY26 := by
  unfold F1GrowthInconsistentWithFY26
  apply not_within_left
  unfold growthPercent
  qclose

-- 100*(128672/60922 - 1) ≈ 111.2078，印刷 111.20，容差 0.01.
theorem F1SalesGrowthMatchesFY25OverFY24_thm : F1SalesGrowthMatchesFY25OverFY24 := by
  unfold F1SalesGrowthMatchesFY25OverFY24
  rw [within_iff]
  unfold growthPercent
  constructor <;> qclose

/-! ## E. PEG -/

-- 51/125.38 ≈ 0.4068 < 0.69.
theorem PegNotReproducedByPrintedGrowth_thm : PegNotReproducedByPrintedGrowth := by
  unfold PegNotReproducedByPrintedGrowth
  apply not_within_left
  unfold peF1 pegF1
  qclose

/-! ## F. 债务口径 -/

theorem DebtCapitalFiguresDisagree_thm : DebtCapitalFiguresDisagree := by
  unfold DebtCapitalFiguresDisagree
  apply not_within_right
  unfold DebtCapitalPage3 DebtCapitalPage9
  qclose

-- 方程 100d/(1+d)=0.1138 唯一解 d≈0.00114，不在 |d-0.13|≤0.005 内.
theorem DebtCapitalConsistentWithDE_not : ¬ DebtCapitalConsistentWithDE := by
  unfold DebtCapitalConsistentWithDE DebtCapitalPage9
  rintro ⟨d, hd, heq⟩
  have hd' := abs_le.mp hd
  have hlo : (125 : ℚ) / 1000 ≤ d := by linarith [hd'.1]
  have hpos : 0 < 1 + d := by linarith
  have hmul : 100 * d = (1138 / 10000) * (1 + d) := (div_eq_iff hpos.ne').mp heq
  have hlin : (100 - 1138 / 10000) * d = 1138 / 10000 := by linarith [hmul]
  have hnz : (100 : ℚ) - 1138 / 10000 ≠ 0 := by qclose
  have hdval : d = (1138 / 10000) / (100 - 1138 / 10000) := by
    rw [eq_div_iff hnz]
    linarith [hlin]
  have hsmall : (1138 / 10000) / (100 - 1138 / 10000) < (125 : ℚ) / 1000 := by qclose
  rw [hdval] at hlo
  linarith [hsmall]

/-! ## G. 第三财季分部与终端市场对账 -/

-- 4050+31040 = 35090，与 35080 相差 10 ≤ 15.
theorem SegmentSumWithinPrint_thm : SegmentSumWithinPrint := by
  unfold SegmentSumWithinPrint
  rw [within_iff]
  unfold q3TotalPrinted printTolMn
  constructor <;> qclose

-- 35080 - 34947 = 133 > 15.
theorem PlatformResidualExceedsPrint_thm : PlatformResidualExceedsPrint := by
  unfold PlatformResidualExceedsPrint PlatformResidual q3TotalPrinted printTolMn
  qclose

theorem PlatformSharesDoNotSumTo100_thm : PlatformSharesDoNotSumTo100 := by
  unfold PlatformSharesDoNotSumTo100 PlatformSharesSum
  qclose

/-! ## H. 利润率桥 -/

-- 未标注的 87/10、663/10、112/10、638/10 被推断为 Nat.div，命题变为 75-8=66 与 75-11=63，
-- 均为假；作为利润率桥的财务模型这是错误口径，故按内核实际类型证明其否定。
theorem OpMarginBridgeCurrent_not : ¬ OpMarginBridgeCurrent := by
  unfold OpMarginBridgeCurrent
  decide

theorem OpMarginBridgePriorYear_not : ¬ OpMarginBridgePriorYear := by
  unfold OpMarginBridgePriorYear
  decide

-- 35080*0.75 - 3050 = 23260，与 23270 相差 10 ≤ 15.
theorem Q3OpIncomeBridge_thm : Q3OpIncomeBridge := by
  unfold Q3OpIncomeBridge
  rw [within_iff]
  unfold printTolMn
  constructor <;> qclose

-- 100*3050/35080 ≈ 8.6944，与 8.7 相差 0.0056 ≤ 0.1.
theorem Q3OpexRatio_thm : Q3OpexRatio := by
  unfold Q3OpexRatio
  rw [within_iff]
  unfold ratioPercent
  constructor <;> qclose

/-! ## I. 评级、基准与期限 -/

theorem SixMonthRelativeToSubIndustry_thm : SixMonthRelativeToSubIndustry := by
  unfold SixMonthRelativeToSubIndustry relativeBuy
  qclose

theorem SixMonthRelativeToSP500_thm : SixMonthRelativeToSP500 := by
  unfold SixMonthRelativeToSP500 relativeBuy
  qclose

theorem TwelveMonthRelativeToSP500_thm : TwelveMonthRelativeToSP500 := by
  unfold TwelveMonthRelativeToSP500 relativeBuy
  qclose

theorem RatingBenchmarkSensitive_thm : RatingBenchmarkSensitive := by
  unfold RatingBenchmarkSensitive relativeBuy
  constructor
  · qclose
  · exact lt_irrefl _

-- 库内 other_horizon_unknown：期限 ≠ 12 个月即拒绝.
theorem RatingHorizonUnresolved_thm : RatingHorizonUnresolved := by
  unfold RatingHorizonUnresolved
  exact other_horizon_unknown .large 6 targetTotalReturn (by decide)

-- 100*0.04/149.43 ≈ 0.026768.
theorem DividendYieldConsistent_thm : DividendYieldConsistent := by
  unfold DividendYieldConsistent
  constructor
  · rw [within_iff]
    unfold ratioPercent spot
    constructor <;> qclose
  · rw [within_iff]
    unfold ratioPercent spot
    constructor <;> qclose

/-! ## J. CAGR 主张与未披露端点 -/

-- 100*(175826/128672 - 1) ≈ 36.65 < 50.5.
theorem PrintedFY26GrowthBelowClaim_thm : PrintedFY26GrowthBelowClaim := by
  unfold PrintedFY26GrowthBelowClaim growthPercent
  qclose

-- 60922*1.505^3 ≈ 207675 < 291445 ≈ 128672*1.505^2.
theorem CagrBaseReadingMatters_thm : CagrBaseReadingMatters := by
  unfold CagrBaseReadingMatters FY27FromFY24Base FY27FromFY25Base
  qclose

/-! ## K. 现金流与回购授权 -/

theorem FY24ShareholderReturnSum_thm : FY24ShareholderReturnSum := by
  unfold FY24ShareholderReturnSum
  rw [within_iff]
  constructor <;> qclose

theorem BuybackAuthorizationBridge_thm : BuybackAuthorizationBridge := by
  unfold BuybackAuthorizationBridge
  qclose

/-! ## L. 其他倍数交叉检验 -/

-- 2.62*57.1 = 149.602 > 149.43 + 0.131.
theorem TTMMultipleSurvivesPrint_thm : TTMMultipleSurvivesPrint := by
  unfold TTMMultipleSurvivesPrint
  apply not_within_right
  unfold spot
  qclose

/-! ## 参数化关系（定义，非断言）：给出非平凡刻画 -/

theorem withinPrint_iff (v printed : ℚ) :
    withinPrint v printed ↔ printed - 1 / 200 ≤ v ∧ v ≤ printed + 1 / 200 := by
  unfold withinPrint
  rw [abs_le]
  constructor
  · intro h
    exact ⟨by linarith [h.1], by linarith [h.2]⟩
  · intro h
    exact ⟨by linarith [h.1], by linarith [h.2]⟩

-- 参数化关系；仅在 0 < eps 时把除法不等式改写为带形.
theorem PEF1Consistent_iff (eps : ℚ) (he : 0 < eps) :
    PEF1Consistent eps ↔ (peF1 - 1 / 5) * eps ≤ spot ∧ spot ≤ (peF1 + 1 / 5) * eps := by
  unfold PEF1Consistent Within multipleOf
  rw [abs_le]
  constructor
  · rintro ⟨h1, h2⟩
    have g1 : peF1 - 1 / 5 ≤ spot / eps := by linarith [h1]
    have g2 : spot / eps ≤ peF1 + 1 / 5 := by linarith [h2]
    exact ⟨(le_div_iff₀ he).mp g1, (div_le_iff₀ he).mp g2⟩
  · rintro ⟨h1, h2⟩
    have g1 : peF1 - 1 / 5 ≤ spot / eps := (le_div_iff₀ he).mpr h1
    have g2 : spot / eps ≤ peF1 + 1 / 5 := (div_le_iff₀ he).mpr h2
    exact ⟨by linarith [g1], by linarith [g2]⟩

-- 低=高=505/1000，故两端点相等：刻画为单点等式.
theorem cagrClaim_iff (start finish : ℚ) (years : ℕ) :
    cagrClaim start finish years ↔
      0 < start ∧ 0 < years ∧ start * (1 + 505 / 1000) ^ years = finish := by
  unfold cagrClaim CompoundBand
  constructor
  · rintro ⟨h1, h2, _, _, h5, h6⟩
    exact ⟨h1, h2, by linarith [h5, h6]⟩
  · rintro ⟨h1, h2, h3⟩
    exact ⟨h1, h2, by qclose, by qclose, by linarith [h3], by linarith [h3]⟩

theorem DataCenterCagrClaim_iff (dcStart dcFinish : ℚ) (years : ℕ) :
    DataCenterCagrClaim dcStart dcFinish years ↔
      0 < dcStart ∧ 0 < years ∧ dcStart * (1 + 579 / 1000) ^ years = dcFinish := by
  unfold DataCenterCagrClaim CompoundBand
  constructor
  · rintro ⟨h1, h2, _, _, h5, h6⟩
    exact ⟨h1, h2, by linarith [h5, h6]⟩
  · rintro ⟨h1, h2, h3⟩
    exact ⟨h1, h2, by qclose, by qclose, by linarith [h3], by linarith [h3]⟩

end AuditNVDA.Zacks20250107
