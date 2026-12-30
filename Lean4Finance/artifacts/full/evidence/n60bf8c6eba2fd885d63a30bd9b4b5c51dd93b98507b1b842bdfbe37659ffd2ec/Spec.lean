import Std

-- 范围：来源为 NVDA 公司研究/估值报告（YCharts，2025-08-27），在范围内。
-- 但第2–13页为披露样板，无 DCF、无目标价推导；目标价 194.22 的依据未给出。
-- 单位约定：报表金额 = 百万美元；价格/EPS/DPS = 毫美元(1e-3 USD)；
-- 百分比 = 0.01个百分点；倍数 = ×100。原件的舍入位数与空白("--")均保留。
-- 本文件只陈述待证命题，不作证明；亦不给出任何新价格或新观点。

namespace NVDA.Audit

-- 报告的股东回报三项收益率（0.01pp 单位）
-- @source 3,5,7,9
def dividendYieldPct : Nat := 2
def netPayoutYieldPct : Nat := 91
def netBuybackYieldPct : Nat := 89
def debtPaydownYieldPct : Nat := 1

-- 净派息率 = 股息率 + 净回购率；债务偿还率不计入
-- @source 3,5,7,9,641,650
def netPayoutIdentity : Prop :=
  dividendYieldPct + netBuybackYieldPct = netPayoutYieldPct ∧
  dividendYieldPct + netBuybackYieldPct + debtPaydownYieldPct ≠ netPayoutYieldPct

-- @source 284,293,289,291,286
def priceMills : Nat := 181770
def marketCapMM : Nat := 4433000
def priceTargetMills : Nat := 194220
def high52Mills : Nat := 184480

-- 目标价高于52周高点；目标价期限为0–18个月且非周期估计（无法核验）
-- @source 284,286,289,675
def targetAbove52WeekHigh : Prop := high52Mills < priceTargetMills

-- 资产负债表恒等式（百万美元）
-- @source 112,113,114,118,119,120,127,128,129
def balanceSheet2025 : Prop := 32270 + 79330 = 111600
-- @source 114,120,129
def balanceSheetLastQtr : Prop := 41410 + 83840 = 125250

-- 营业利润率与 EBIT 利润率逐年完全相同（0.01pp）
-- @source 51,52,53,54,55,56,57,58,597
def opMargins : List Nat := [1892, 2849, 3318, 3286, 2648, 2768, 3731, 2068, 5412, 6242, 5803]
def ebitMargins : List Nat := [1892, 2849, 3318, 3286, 2648, 2768, 3731, 2068, 5412, 6242, 5803]
-- 文档定义 EBIT 利润率=营业利润/销售额，故二者恒等；EBIT 无独立披露
def marginsIdentical : Prop := opMargins = ebitMargins

-- TTM 口径
-- @source 50,74,98,157,181
def revenueTTMMM : Nat := 148520
def netIncomeTTMMM : Nat := 76770
def fcfTTMMM : Nat := 72060
def epsTTMDilMills : Nat := 3100
def dpsTTMMills : Nat := 40

-- TTM 市盈率 58.64 可由 181.77 / 3.10 复现（舍入到0.01）
-- @source 98,284,332,387
def peTTMReproduced : Prop :=
  58635 * 3100 ≤ 181770 * 10000 ∧ 181770 * 10000 < 58645 * 3100

-- 前瞻市盈率 41.64：181.77 / 4.366 = 41.633，低于 41.635，故不能舍入为 41.64
-- @source 258,284,432
def eps2026Mills : Nat := 4366
def peForwardNotReproduced : Prop := 181770 * 10000 < 41635 * 4366

-- TTM 市销率 30.27 与 4.433T / 148.52B（=29.85）不符
-- @source 50,293,332,392
def psTTMNotReproduced : Prop := 4433000 * 100 < 3027 * 148520

-- Price/FCF 62.39 与 4.433T / 72.06B（=61.52）不符
-- @source 157,293,402
def priceFcfNotReproduced : Prop := 4433000 * 100 < 6239 * 72060

-- 倍数块内部一致：EV/FCF÷Price/FCF 与 EV/Revenue÷P/S 相差 <0.5%
-- @source 392,402,417,422
def evImpliedRatiosAgree : Prop :=
  6091 * 3027 ≤ 2956 * 6239 ∧ 2956 * 6239 ≤ 6091 * 3027 + 6091 * 3027 / 200

-- 两个比值均 <1，隐含 EV < 市值（净现金）；现金未披露，EV 不可核验
-- @source 392,402,417,422,627,637
def evBelowMarketCap : Prop := 6091 < 6239 ∧ 2956 < 3027

-- 2025 财年：NI 72.88B，资产 111.60B，权益 79.33B
-- @source 73,113,128
def netIncome2025MM : Nat := 72880
def assets2025MM : Nat := 111600
def equity2025MM : Nat := 79330

-- 文档定义 ROA = 净利润 / 总资产（取 111.60B），与所报 82.20% 不符
-- @source 216,685
def roa2025ContradictsStatedDef : Prop := 72880 * 10000 ≠ 8220 * 111600

-- 所报 82.20% 与期初期末两点平均资产（88,665）一致，容差按0.005pp
-- @source 112,113,216
def avgAssets2025 : Nat := (65730 + 111600) / 2
def roa2025MatchesAvgAssets : Prop :=
  72880 * 10000 ≤ 8220 * avgAssets2025 ∧
  8220 * avgAssets2025 - 72880 * 10000 ≤ 5 * avgAssets2025 / 10

-- 所报 ROE 119.2% 与两点平均权益（61,155）一致，容差按0.05pp（一位小数）
-- @source 127,128,228,687
def avgEquity2025 : Nat := (42980 + 79330) / 2
def roe2025MatchesAvgEquity : Prop :=
  72880 * 10000 ≤ 11920 * avgEquity25 ∧
  11920 * avgEquity25 - 72880 * 10000 ≤ 5 * avgEquity25
where avgEquity25 := avgEquity2025

-- 口径冲突：定义称“净利润/总资产”，另一处称“最近5个季度平均”
-- @source 685,687,940,951
def avgConventionConflict : Prop :=
  avgAssets2025 ≠ 5 * avgAssets2025 ∧ avgEquity2025 ≠ 5 * avgEquity2025

-- 派息率：定义 = 已付股息 / 净利润（两者皆正），所报为负号
-- @source 83,180,192,668
def payout2025Pct : Int := -114
def payout2025SignFlipped : Prop :=
  payout2025Pct < 0 ∧ (34 * 10000 : Nat) / 2968 = 114

-- 3 年营收增速 69.25% = FY2022 26.91B → FY2025 130.50B 的年化复合（百万×10）
-- @source 47,49,358
def revenue3yCagrConsistent : Prop :=
  999 * 13050 * 1000000000000 ≤ 1000 * 2691 * 16925 ^ 3 ∧
  1000 * 2691 * 16925 ^ 3 ≤ 1001 * 13050 * 1000000000000

-- 股息率 0.02%：0.04 / 181.77 = 0.0220%，落在 [0.015%, 0.025%) 舍入窗内
-- @source 3,181,284
def divYieldRounding : Prop :=
  1500 * 181770 ≤ 40 * 10000000 ∧ 40 * 10000000 < 2500 * 181770

-- 隐含股数：市值/价格 24,388 百万股；空头 194.88M ÷ 0.80% = 24,360 百万股
-- @source 21,27,284,293
def sharesImpliedAgree : Prop :=
  24360 * 100 ≤ 24388 * 101 ∧ 24388 * 99 ≤ 24360 * 100

-- 流通股 < 总股本（0.83% > 0.80%）
-- @source 21,25,27
def floatBelowOutstanding : Prop := 19488 * 100 / 83 < 19488 * 100 / 80

-- TTM ROA/ROE 印为 "--"，而 TTM 净利润与收入存在；所需资产基数未指定
-- @source 50,74,217,229,242
def ttmRoaByBase (a : Nat) : Nat := 76770 * 10000 / a
def ttmRoaReported : Option Nat := none
def ttmRoaAbsent : Prop := ttmRoaReported = none
def ttmRoaUnderdetermined : Prop :=
  ttmRoaByBase 65730 ≠ ttmRoaByBase 111600 ∧
  ttmRoaByBase 111600 ≠ ttmRoaByBase 125250 ∧ ttmRoaAbsent

-- 估计列的财年归属未定："Last Fiscal Period: --"；Q2 2026 与 2026 列的期间映射不可判定
-- @source 244,249,294
def lastFiscalPeriod : String := "--"
def fiscalPeriodUnstated : Prop := lastFiscalPeriod = "--"

end NVDA.Audit
