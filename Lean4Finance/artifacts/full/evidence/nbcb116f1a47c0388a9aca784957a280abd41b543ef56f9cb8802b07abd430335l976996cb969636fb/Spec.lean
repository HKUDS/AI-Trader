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
