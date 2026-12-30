import Std

/-!
Zacks《NVIDIA Corporation (NVDA)》报告（2025-01-07）审计规范。
范围：在范围内（公司研究＋目标价＋估值倍数＋盈利预测）。
证据行 id|page|text；`-- @source` 后为证据 id。
单位：金额 $M（`…M`）或每股美分；倍数/百分比按命名取 ×100、×1000。
缺口：第 10 页 “Analyst Earnings Model”(717-720) 仅有标题，模型表未取得，
      故 FY2027 收入、50.5%/57.9% CAGR、前瞻 12 个月 EPS 均无法核验。
-/

namespace ZacksNVDA

def near (x y tol : Nat) : Prop := x ≤ y + tol ∧ y ≤ x + tol
def growthX10 (now prev : Nat) : Nat := now * 1000 / prev - 1000
def pctOfX100 (part whole : Nat) : Nat := part * 10000 / whole

-- @source 1,2,420,423
structure Quote where
  priceCents : Nat
  targetCents : Nat
  fwdX100 : Nat
  tgtX100 : Nat

def nvda : Quote := { priceCents := 14943, targetCents := 15700, fwdX100 := 3658, tgtX100 := 3841 }

-- 目标价隐含涨幅 506 = +5.06%；评级 Neutral(6) 定义为“与市场同步”(768)，
-- 报告未给出任何市场回报基准，故二者无法由证据调和。
def impliedUpsideX100 : Nat := nvda.targetCents * 10000 / nvda.priceCents - 10000
def neutralRatingWithPositiveUpside : Prop := impliedUpsideX100 > 0

-- @source 2,423,133
def ptEpsBand (e : Nat) : Prop :=
  nvda.tgtX100 * e ≤ 100 * nvda.targetCents ∧
  100 * nvda.targetCents < nvda.tgtX100 * (e + 1)

def ptEpsUnique (e : Nat) : Prop := ptEpsBand e → e = 408
def ptEpsAboveAllDisclosed : Prop := ptEpsBand 408 ∧ 408 > 399
def ptSameEpsAsSpot (e : Nat) : Prop :=
  ptEpsBand e →
    (nvda.fwdX100 * e ≤ 100 * nvda.priceCents ∧
     100 * nvda.priceCents < nvda.fwdX100 * (e + 1))

-- @source 105,106,107,108,109,146
def fy26SalesQ : Nat := 37982 + 42581 + 46150 + 49114
def fy26SalesSumOffBy1 : Prop := fy26SalesQ = 175826 + 1
-- @source 111,112,113,114,115
def fy25SalesSumExact : Prop := 26044 + 30040 + 35082 + 37506 = 128672
-- @source 117,118,119,120,121
def fy24SalesSumExact : Prop := 7192 + 13507 + 18120 + 22103 = 60922
-- @source 129,130,131,132,133,146
def fy26EpsQ : Nat := 87 + 96 + 104 + 111
def fy26EpsSumOffBy1 : Prop := fy26EpsQ + 1 = 399
-- @source 135,136,137,138,139
def fy25EpsSumExact : Prop := 61 + 68 + 81 + 83 = 293
-- @source 141,142,143,144,145
def fy24EpsSumExact : Prop := 11 + 27 + 40 + 52 = 130

-- TTM 口径 = 截至 Q3FY25 的四个季度（Q4FY24..Q3FY25）。
-- @source 113,114,120,121,135,136,137,138,144,366
def ttmSalesM : Nat := 22103 + 26044 + 30040 + 35082
def ttmEpsCents : Nat := 52 + 61 + 68 + 81
def ttmWindowSales : Prop := ttmSalesM = 113269
def ttmWindowEps : Prop := ttmEpsCents = 262
-- @source 93,65,437
def psTTMCheck : Prop := near (3659540 * 100 / ttmSalesM) 3231 1
-- @source 87,366,1
def peTTMCheck : Prop := 262 * 5700 ≤ 14943 * 100 ∧ 14943 * 100 ≤ 262 * 5720
-- @source 89,139,1
def peF1Exact : Prop := 293 * 5100 = 14943 * 100
-- @source 458,454
def earningsYieldRounding : Prop := 5100 * 196 < 1000000 ∧ 1000000 < 5100 * 197

-- @source 437,450,248,373,459,474
def equityM : Nat := 3659540 * 100 / 5553
def deX100 : Nat := 8460 * 100 / equityM
def debtEquityOK : Prop := near deX100 13 1
def dcapX100 : Nat := 8460 * 10000 / (8460 + equityM)
def debtCapitalOK : Prop := near dcapX100 1138 1
-- @source 246,247
def page3LeverageConflict : Prop := 1600 > dcapX100 + 100
def netCashPositive : Prop := 38400 > 8460
-- @source 479,477,366
def sharesM : Nat := 3659540 * 100 / 14943
def ttmNiM : Nat := ttmEpsCents * sharesM / 100
def roeOnEndEquityX100 : Nat := ttmNiM * 10000 / equityM
def roeBasisNotDisclosed : Prop := 11483 > roeOnEndEquityX100 + 500

-- @source 482,466,109,115
def growthF1F0 (f0 f1 x100 : Nat) : Prop := f0 * x100 ≠ f1 * 10000
def salesGrowthVsFY25 : Prop := growthF1F0 128672 175826 11120
def salesGrowthVsFY24 : Prop := growthF1F0 60922 175826 11120
-- @source 467,133,139,145
def epsGrowthVsFY25 : Prop := growthF1F0 293 399 12538
def epsGrowthVsFY24 : Prop := growthF1F0 130 399 12538
-- @source 91,448,454,467
def pegImpliedGrowthX100 : Nat := 5100 * 100 / 68
def pegImpliedGrowthNe : Prop := pegImpliedGrowthX100 ≠ 12538

-- @source 311,360,79
def salesSurpriseConflict : Prop := 5600 > 527 + 5

-- @source 320,321,322,325,326,312
def q3SegSum : Nat := 4050 + 31040
def q3SegSumRounding : Prop := q3SegSum = 35082 + 8
def q3GraphicsShareOK : Prop := near (pctOfX100 4050 35082) 1150 5
def q3CNSShareOK : Prop := near (pctOfX100 31040 35082) 8850 5
-- @source 328,335,338,341,344,312
def q3EndMarkets : Nat := 30770 + 3280 + 454 + 346 + 97
def q3EndMarketResidual : Prop := q3EndMarkets + 135 = 35082
def proVizShareHigh : Prop := 454 * 1000 < 14 * 35082
def autoShareHigh : Prop := 346 * 1000 < 12 * 35082
def dcShareOK : Prop := near (pctOfX100 30770 35082) 8770 5
def gamingShareOK : Prop := near (pctOfX100 3280 35082) 930 5
-- @source 347,349,352,312
def opMarginOK : Prop := 663 * 35082 ≤ 23270 * 1000 ∧ 23270 * 1000 < 664 * 35082
def opexShareOK : Prop := near (pctOfX100 3050 35082) 870 10
def opIncomeBridgeGap : Prop := 35082 * 75 / 100 - 3050 = 23261 ∧ 23261 ≠ 23270
-- @source 307,308,311,312,112,119,136,138
def q3RevYoY : Prop := near (growthX10 35082 18120) 940 5
def q3RevQoQ : Prop := near (growthX10 35082 30040) 170 5
def q3EpsYoY : Prop := near (growthX10 81 40) 1030 5
def q3EpsQoQ : Prop := near (growthX10 81 68) 190 5

-- @source 383,114,347
def q4GuideBand : Prop := 37500 * 98 / 100 ≤ 37506 ∧ 37506 ≤ 37500 * 102 / 100
def gmGuidedDown : Prop := 7350 < 7500

-- @source 252,255,374,376
def fcfConvFY24 : Nat := 11220 * 100 / 28090
def fcfConv9M25 : Nat := 45200 * 100 / 47500
def fcfBasisUnexplained : Prop := fcfConv9M25 > fcfConvFY24 + 50
-- @source 254,256,377,378,380,381
def fy24ReturnsRounding : Prop := 395 + 9530 = 9925 ∧ near 9925 9930 5
def buybackAuthBridge : Prop := 57500 - 46500 = 11000
-- @source 443,437,248
def cashPriceOK : Prop := near (38400 * 100 / 3659540) 1 1
-- @source 71,441,1
def divYieldOK : Prop := near (4 * 100000 / 14943) 30 5
-- @source 75,692
def industryRankOK : Prop := near ((250 - 192) * 1000 / 250) 230 5
-- @source 80,500
def estRevisionOK : Prop := near 39 40 1

-- 50.5% CAGR “through fiscal 2025-2027” 需 FY2027 收入（未披露）；
-- 以 FY2025E 128,672 为基期只是本规范的前提，报告未说明基期。
-- @source 44,109,115,121
def rev27Floor : Nat := 128672 * 1505 * 1505 / 1000000
def cagr50_5NeedsFY27 : Prop := rev27Floor > 175826
def fy26GrowthBelowCagr : Prop := 175826 * 10000 < 128672 * 15050
def cagrNotFY24to26 : Prop := 175826 * 1000000 ≠ 60922 * 1505 * 1505
-- @source 229
structure DcSeries where
  dc25 : Nat
  dc27 : Nat
def dcCagr57_9 (s : DcSeries) : Prop := s.dc27 * 1000000 ≥ s.dc25 * 1579 * 1579

end ZacksNVDA
