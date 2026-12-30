import ResearchCore.Finance
import ResearchCore.InvestmentChain

set_option autoImplicit false

namespace ResearchCore.NvdaAudit
open ResearchCore.Finance ResearchCore.InvestmentChain

/- 单位：股价/目标价 USD/股；财务金额 USDmn；市值已由 USDbn 换算为 USDmn。
   报告日期 18 Nov 2026，报价基准 20 Nov 2026。 -- @source 0,46,51,52,53,68 -/

-- @source 46,51,25,63
def spot : ℚ := 12553 / 100
def tp : ℚ := 200
def peg : ℚ := 13
def fwdPE : ℚ := 819 / 100
def mcap : ℚ := 3031170

/- 原文未披露股数。sharesImpl 是由市值与报价推出的隐含股数，属本规格的声明前提，
   不是原文事实；P/E 行本身与该股数并不一致（见 peShareConflict）。 -- @source 52,46 -/
def sharesImpl : ℚ := mcap / spot

def fiscalEPS (shares net : ℚ) : ℚ := net / shares

-- @source 128,129
def eps27 : ℚ := fiscalEPS sharesImpl 233714
def eps28 : ℚ := fiscalEPS sharesImpl 397591

/- 13x 所隐含的每股收益；原文未给出 CY27F EPS 数值。 -- @source 25 -/
def cyEPSImpl : ℚ := tp / peg

/- 日历年桥：FY Jan 2027 与 FY Jan 2028 按权重混合；权重为 FY27 占比。 -- @source 124,128,129 -/
def bridgeWeight (shares : ℚ) : ℚ :=
  (fiscalEPS shares 397591 - tp / peg) /
  (fiscalEPS shares 397591 - fiscalEPS shares 233714)

def CalendarBridge (shares w : ℚ) : Prop :=
  0 < shares ∧
  tp = peg * periodProfit (fiscalEPS shares 233714) (fiscalEPS shares 397591) w

-- @source 25,128,129
def epsBetweenFiscalYears : Prop := eps27 < cyEPSImpl ∧ cyEPSImpl < eps28

-- @source 25,124,128,129
def bridgeExists : Prop := ∃ w, CalendarBridge sharesImpl w
def bridgeWeightInterior : Prop := 0 < bridgeWeight sharesImpl ∧ bridgeWeight sharesImpl < 1
def bridgeUnique : Prop := ∀ w, CalendarBridge sharesImpl w → w = bridgeWeight sharesImpl

/- 评级口径：12 个月绝对总回报，>10%（大盘）/ >15%（小盘）。 -- @source 323,327 -/
def BuyFromEPS (epsValue : ℚ) : Prop :=
  buyThreshold .large < totalReturn (peg * epsValue) spot 0

/- 若把“13x”当作 FY2027(F) 基数（与表中 FY27 P/E=13.0 同形），则目标价不足买入门槛。 -- @source 25,201,128 -/
def fy27BasisFailsBuy : Prop := ¬ BuyFromEPS eps27

-- @source 25,51,323
def blendedBasisBuys : Prop :=
  ∀ w, CalendarBridge sharesImpl w → BuyFromEPS (periodProfit eps27 eps28 w)

/- 印刷的 %y/y 与相邻年度金额的复算差异；容差 0.05pp（一位小数舍入）。 -- @source 94,143 -/
def growthRow (prev cur printed : ℚ) : Prop :=
  Within (growthPercent prev cur) printed (1 / 20)

-- @source 140,141,147
def fcf28GrowthMismatch : Prop := ¬ growthRow 181115 342345 (896 / 10)

-- @source 127,128,134
def profit27GrowthMismatch : Prop := ¬ growthRow 116996 233714 (990 / 10)

-- @source 152,153,159
def capex28GrowthMismatch : Prop := ¬ growthRow 12285 15805 (301 / 10)

/- 正文称 FY28 收入增长 c.75%，表内为 73.0%；两者不能同时成立。 -- @source 20,92,93,99 -/
def textTableGrowthConflict : Prop :=
  ¬ Within (growthPercent 424153 733933) 75 (1 / 20)

/- 表头股息率 0.03% 与表内 FY2027(F) 0.6% 不一致（口径未标注）。 -- @source 59,213 -/
def dividendYieldConflict : Prop := ¬ Within (3 / 100) (6 / 10) (1 / 20)

/- 前提：表头 Fwd. P/E 与 13x 目标倍数共用同一 CY27F EPS。 -- @source 25,63,46,51 -/
def CommonEPSBasis (epsValue : ℚ) : Prop :=
  epsValue = cyEPSImpl ∧ fwdPE * epsValue = spot

def headerForwardPEConflict : Prop := ¬ ∃ epsValue, CommonEPSBasis epsValue
def headerImpliedTarget : ℚ := peg * spot / fwdPE
def headerTargetConflict : Prop := headerImpliedTarget ≠ tp

/- 同一股价下，FY26 与 FY28 的 P/E 行隐含不同股数，故 P/E 行不能由单一股数复现。 -- @source 127,129,200,202,46 -/
def peShareConflict : Prop :=
  (116996 * (269 / 10)) / spot ≠ (397591 * (75 / 10)) / spot

/- 报价基准日晚于报告日（同一 2026 年 11 月）。 -- @source 0,68 -/
def quoteAfterReportDate : Prop := ¬ ((20261120 : Nat) ≤ 20261118)

/- 对照检验：FCF 收益率与市值一致，支持 sharesImpl 这一市值口径。 -- @source 52,141,226 -/
def fcfYieldTiesMcap : Prop := Within (ratioPercent mcap 342345) (113 / 10) (1 / 20)

/- 对照检验：表内 FY28 毛利率落在正文 72–73% 区间内。 -- @source 27,93,105 -/
def fy28GrossMarginInTextBand : Prop :=
  72 ≤ ratioPercent 733933 530365 ∧ ratioPercent 733933 530365 ≤ 73

/- 对照检验：按 200 目标价，两种市值分类门槛均满足；原文未声明分类。 -- @source 46,51,323 -/
def buyUnderBothCaps : Prop :=
  buyThreshold .large < totalReturn tp spot 0 ∧ buyThreshold .small < totalReturn tp spot 0

/- 主要缺口：CY27F EPS 未披露，4QFY27 USD130bn 指引缺季度拆分，二者均无法在此检验。 -- @source 19,25 -/
def auditClaim : Prop :=
  epsBetweenFiscalYears ∧ bridgeWeightInterior ∧ bridgeExists ∧ bridgeUnique ∧
  fy27BasisFailsBuy ∧ blendedBasisBuys ∧
  fcf28GrowthMismatch ∧ profit27GrowthMismatch ∧ capex28GrowthMismatch ∧
  textTableGrowthConflict ∧ dividendYieldConflict ∧
  headerForwardPEConflict ∧ headerTargetConflict ∧ peShareConflict ∧
  quoteAfterReportDate ∧
  fcfYieldTiesMcap ∧ fy28GrossMarginInTextBand ∧ buyUnderBothCaps

end ResearchCore.NvdaAudit
