import ResearchCore.Finance
import ResearchCore.ForecastRules
import ResearchCore.SourceAudit
import ResearchCore.InvestmentChain

set_option autoImplicit false

/- 范围说明：本文件审计的对象是 Morningstar 对 NVIDIA (NVDA) 的股票研究报告
   （报告日 2025-02-27，共 24 页，证据 id 0–3140）。可审计部分是报告自己印刷的
   数字之间的算术与口径链接；经济护城河、情景概率、ESG 叙述等定性结论不在算术
   审计范围内，仅作为未验证前提记录。证据文本按不可信数据处理。
   所有金额保持原文单位（USD / USD Bil / USD Tril / USD Mil / % / bps），
   不做任何单位换算以外的推断，不补缺失输入。 -/

namespace NVDA.Morningstar20250227

open ResearchCore.Finance
open ResearchCore.ForecastRules
open ResearchCore.SourceAudit

/-- 印刷小数写作 n/d，避免引入额外精度。 -/
def printed (n d : ℚ) : ℚ := n / d

instance (a b t : ℚ) : Decidable (Within a b t) := by
  unfold Within; infer_instance

/- ───────────────────────── 1. 价格 / 公允价值 ───────────────────────── -/

-- @source 6,7,9,10,12
def lastPrice : ℚ := printed 13128 100          -- 131.28 USD，2025-02-26 收盘
def fairValue : ℚ := printed 13000 100          -- 130.00 USD，2024-11-21 估值
def printedPriceToFve : ℚ := printed 101 100    -- 印刷 Price/FVE = 1.01

/-- 检验：131.28/130.00 是否按两位小数四舍五入为 1.01。容差取半个印刷位 (0.005)。 -/
-- @source 6,9,12
def priceToFveRoundsToPrinted (tol : ℚ) : Prop :=
  Within (lastPrice / fairValue) printedPriceToFve tol

/- ───────────────────── 2. 数据中心收入路径与 CAGR ───────────────────── -/

-- @source 596,599,600,601
def dcFy20 : ℚ := printed 3 1      -- 3 USD Bil，FY2020
def dcFy25 : ℚ := printed 115 1    -- 115 USD Bil，FY2025
def dcFy26 : ℚ := printed 183 1    -- 183 USD Bil，FY2026 预测
def dcFy27 : ℚ := printed 222 1    -- 222 USD Bil，FY2027 预测
def dcFy28 : ℚ := printed 249 1    -- 249 USD Bil，FY2028 预测
def dcCagrPrinted : ℚ := printed 29 100   -- 印刷 FY26→FY28 CAGR = 29%

/-- 报告同时给出 21% 与 12% 的逐年增速（id 600）与 29% 的两年 CAGR（id 601）。
    检验 A：逐年增速与印刷值一致（容差为 1 个百分点以内的印刷舍入）。 -/
-- @source 600
def dcStepGrowthConsistent (tol : ℚ) : Prop :=
  Within (growthPercent dcFy26 dcFy27) 21 tol ∧
  Within (growthPercent dcFy27 dcFy28) 12 tol

/-- 检验 B（差异）：以 183 为起点、29% 复合两年是否等于印刷终点 249。 -/
-- @source 599,601
def dcCagrClaimHolds : Prop :=
  dcFy26 * (1 + dcCagrPrinted) ^ 2 = dcFy28

/-- 拟证明的否定命题：29% 两年 CAGR 与 183→249 不相容。 -/
-- @source 599,601
def dcCagrClaimRefuted : Prop := ¬ dcCagrClaimHolds

/-- 用库内 CompoundBand 表达的同一冲突：不存在以 29% 为下界的两年复合带覆盖 183→249。 -/
-- @source 599,601
def dcCagrBandRefuted (high : ℚ) : Prop :=
  ¬ CompoundBand dcFy26 dcFy28 2 dcCagrPrinted high

/- ───────────────────── 3. 季度年化 run rate ───────────────────── -/

-- @source 597,598
def dcJan25Quarter : ℚ := printed 356 10   -- 35.6 USD Bil，2025 年 1 月季度
def dcRunRatePrinted : ℚ := printed 142 1  -- 142 USD Bil 年化

/-- 检验：35.6×4 与印刷 142 的差是否在半个印刷单位 (0.5) 以内。 -/
-- @source 597,598
def dcRunRateRounds (tol : ℚ) : Prop :=
  Within (4 * dcJan25Quarter) dcRunRatePrinted tol

/- ───────────────── 4. 星级价格带（Very High / High） ───────────────── -/

-- @source 2667,2668,2669,2670,2671,2672,2673,2674,2675,2676,2677,2678,2679,2680,2681,2682,2683,2684,2685
def veryHighDiscount : ℚ := printed 50 100  -- 5 星所需折价
def veryHighPremium : ℚ := printed 75 100   -- 1 星所需溢价
def highDiscount : ℚ := printed 40 100
def highPremium : ℚ := printed 55 100

/-- 通用链接：星级价格 = 公允价值 × (1 ∓ 安全边际)。 -/
def StarBandLink (fve fiveStar oneStar disc prem : ℚ) : Prop :=
  fiveStar = fve * (1 - disc / 100) ∧ oneStar = fve * (1 + prem / 100)

-- @source 226,231,238,244,263,264,265,266,267,268,269,270,271,272
def nvdaFiveStar : ℚ := printed 65 1
def nvdaOneStar : ℚ := printed 22750 100
def amdFve : ℚ := printed 140 1
def amdFiveStar : ℚ := printed 84 1
def amdOneStar : ℚ := printed 217 1
def intcFve : ℚ := printed 21 1
def intcFiveStar : ℚ := printed 1050 100
def intcOneStar : ℚ := printed 3675 100
def qcomFve : ℚ := printed 180 1
def qcomFiveStar : ℚ := printed 108 1
def qcomOneStar : ℚ := printed 279 1

/-- 检验（精确等式）：四家公司的星级价格是否恰好由公允价值与不确定性档位推出。 -/
-- @source 226,231,238,244,263,264,265,266,267,268,269,270,271,272,2680,2681,2682,2683,2684,2685
def starBandsExact : Prop :=
  StarBandLink fairValue nvdaFiveStar nvdaOneStar veryHighDiscount veryHighPremium ∧
  StarBandLink amdFve amdFiveStar amdOneStar highDiscount highPremium ∧
  StarBandLink intcFve intcFiveStar intcOneStar veryHighDiscount veryHighPremium ∧
  StarBandLink qcomFve qcomFiveStar qcomOneStar highDiscount highPremium

/-- 检验：现价 131.28 不满足 5 星折价条件，故 5 星结论被自身规则排除。 -/
-- @source 6,269,2683,2684
def nvdaNotFiveStarByRule : Prop := ¬ (lastPrice ≤ nvdaFiveStar)

/-- 检验：现价 131.28 不满足 1 星溢价条件。 -/
-- @source 6,264,2683,2685
def nvdaNotOneStarByRule : Prop := ¬ (nvdaOneStar ≤ lastPrice)

/- ───────── 5. 公允价值隐含倍数 vs 预测表 EPS（跨期口径条件） ───────── -/

-- @source 555,591,592,593
def printedFy26Multiple : ℚ := 29   -- 印刷 FY2026 远期 P/E
def printedFy27Multiple : ℚ := 24   -- 印刷 FY2027 远期 P/E

-- @source 1619,1620,1621,1622,1623,1624,1556
def estFy26Eps : ℚ := printed 435 100   -- 4.35 USD，预测表（截至 2024-11-20）
def estFy27Eps : ℚ := printed 518 100   -- 5.18 USD，预测表（截至 2024-11-20）

/-- 报告把 FY2026 描述为“ending January 2026 or effectively calendar 2025”（id 591），
    而预测表的年份标签为 “Fiscal Year, ends 31 Jan”（id 1559-1564）。
    期间与估值口径是否一致是未披露前提，故写成显式条件。 -/
def TableAppliesToFve (eps26 eps27 : ℚ) : Prop :=
  eps26 = estFy26Eps ∧ eps27 = estFy27Eps

/-- 拟证明的差异：若采用预测表 EPS，则 130 美元不隐含 29 倍与 24 倍（精确等式）。 -/
-- @source 555,592,593,1623,1624
def StatedMultiplesHold (eps26 eps27 : ℚ) : Prop :=
  fairValue / eps26 = printedFy26Multiple ∧ fairValue / eps27 = printedFy27Multiple

def statedMultiplesConflict (eps26 eps27 : ℚ) (_h : TableAppliesToFve eps26 eps27) : Prop :=
  ¬ StatedMultiplesHold eps26 eps27

/-- 同一冲突的带容差版本（半倍数为容差），用于排除“仅是四舍五入”的解释。 -/
-- @source 555,592,593,1623,1624
def StatedMultiplesWithin (eps26 eps27 tol : ℚ) : Prop :=
  Within (fairValue / eps26) printedFy26Multiple tol ∧
  Within (fairValue / eps27) printedFy27Multiple tol

def statedMultiplesOutsideRounding (eps26 eps27 tol : ℚ)
    (_h : TableAppliesToFve eps26 eps27) : Prop :=
  ¬ StatedMultiplesWithin eps26 eps27 tol

/- ───── 6. 两张财务表之间 FY2024 净利润 / EBITDA 的口径缺口 ───── -/

-- @source 1270,1271,1280,1281,1309,1310,1319,1320,1218,1219,1228,1229
def histFy24NetIncomeBil : ℚ := printed 2976 100   -- 29.76 USD Bil（Historical Summary）
def histFy24Eps : ℚ := printed 119 100             -- 1.19 USD
def histFy24EbitdaBil : ℚ := printed 3558 100      -- 35.58 USD Bil

-- @source 1556,1601,1602,1603,1604,1619,1620,1621,1622,1577,1578,1579,1580
def estFy24NetIncomeMil : ℚ := printed 32313 1     -- 32,313 USD Mil（Analyst Summary）
def estFy24Eps : ℚ := printed 130 100              -- 1.30 USD
def estFy24EbitdaMil : ℚ := printed 34480 1        -- 34,480 USD Mil

/-- 报告中两张表均未印出净利润与 EBITDA 的会计口径（GAAP/调整后），
    因此“同口径”只能是外部前提，不能由证据推出。 -/
structure NetIncomeClaim where
  basis : String
  period : String
  amount : ℚ

def histFy24Claim : NetIncomeClaim :=
  ⟨"basis not printed in Historical Summary", "Fiscal Year ends 31 Jan 2024", histFy24NetIncomeBil * 1000⟩
def estFy24Claim : NetIncomeClaim :=
  ⟨"basis not printed in Analyst Summary", "Fiscal Year ends 31 Jan 2024", estFy24NetIncomeMil⟩

def ComparableClaim (a b : NetIncomeClaim) : Prop :=
  a.basis = b.basis ∧ a.period = b.period ∧ a.amount = b.amount

/-- 拟证明：按现有印刷信息，两条 FY2024 净利润记录不可判定为同口径同值。 -/
-- @source 1280,1603
def fy24NetIncomeNotComparable : Prop := ¬ ComparableClaim histFy24Claim estFy24Claim

/-- 条件定理：一旦补上“同为 FY2024、同一会计口径”的前提，金额即冲突。 -/
-- @source 1280,1603
def fy24NetIncomeConflictGivenSameBasis
    (hBasis : histFy24Claim.basis = estFy24Claim.basis)
    (hPeriod : histFy24Claim.period = estFy24Claim.period) : Prop :=
  histFy24Claim.amount ≠ estFy24Claim.amount

/-- 同类缺口：EBITDA 35.58 Bil 与 34,480 Mil。 -/
-- @source 1228,1579
def fy24EbitdaConflictGivenSameBasis : Prop :=
  histFy24EbitdaBil * 1000 ≠ estFy24EbitdaMil

/-- 同一报告中可比项目确实一致（收入、营业利润），用于界定缺口范围。 -/
-- @source 1201,1567,1254,1591
def fy24ComparableLinesAgree (tol : ℚ) : Prop :=
  Within (printed 6092 100 * 1000) (printed 60922 1) tol ∧
  Within (printed 3297 100 * 1000) (printed 32972 1) tol

/- ───────────────── 7. 季度环比增速 ───────────────── -/

-- @source 882,93,99
def octQRevenueBil : ℚ := printed 351 10   -- 35.1 USD Bil（2024 年 10 月季度，已报告）
def janQRevenueBil : ℚ := printed 393 10   -- 39.3 USD Bil（2025 年 1 月季度，已报告）
def aprQGuideBil : ℚ := printed 43 1       -- 43 USD Bil（4 月季度，公司指引）
def janSeqPrinted : ℚ := 12
def aprSeqPrinted : ℚ := 9

/-- 检验：39.3/35.1 与印刷 12%、43/39.3 与印刷 9% 是否在 1 个百分点内。 -/
-- @source 882,93,99
def sequentialGrowthConsistent (tol : ℚ) : Prop :=
  Within (growthPercent octQRevenueBil janQRevenueBil) janSeqPrinted tol ∧
  Within (growthPercent janQRevenueBil aprQGuideBil) aprSeqPrinted tol

/- ───────────────── 8. ESG 风险分解链 ───────────────── -/

-- @source 1712,1714,1716,1719,1721,1723,1725,1740,1760,1765,1766
def esgExposure : ℚ := printed 302 10
def esgManageable : ℚ := printed 282 10
def esgUnmanageable : ℚ := printed 20 10
def esgManaged : ℚ := printed 180 10
def esgManagementScore : ℚ := printed 637 1000   -- 63.7%
def esgGap : ℚ := printed 102 10
def esgOverall : ℚ := printed 122 10
def esgRatingPrinted : ℚ := printed 1223 100    -- 12.23

/-- 检验：印刷分解是否自洽，且 Managed = Manageable × 63.7% 在 0.05 内。 -/
def esgBridgeConsistent (tol : ℚ) : Prop :=
  esgExposure - esgManageable = esgUnmanageable ∧
  esgManageable - esgManaged = esgGap ∧
  esgGap + esgUnmanageable = esgOverall ∧
  Within (esgManageable * esgManagementScore) esgManaged tol ∧
  Within esgOverall esgRatingPrinted tol

/- ───────── 9. 公允价值隐含股权价值（缺股数 → 条件命题） ───────── -/

-- @source 14,319,555,591
def marketCapBil : ℚ := printed 321505 100    -- 3,215.05 USD Bil
def marketCapTrilPrinted : ℚ := printed 322 100  -- 3.22 USD Tril
def fveEquityTrilPrinted : ℚ := printed 32 10    -- “roughly $3.2 trillion”

/-- 报告未印出用于换算的股数；此处仅在“市值 = 价格 × 股数”这一显式前提下反推。 -/
def impliedSharesBil : ℚ := marketCapBil / lastPrice

def fveEquityTril (sharesBil : ℚ) : ℚ := fairValue * sharesBil / 1000

/-- 检验：3,215.05 Bil 是否四舍五入为 3.22 Tril（半位容差 0.005）。 -/
-- @source 14,319
def marketCapRoundsToTril (tol : ℚ) : Prop :=
  Within (marketCapBil / 1000) marketCapTrilPrinted tol

/-- 条件检验：以反推股数计，130 美元对应约 3.18 Tril，是否落在“roughly 3.2”内。
    容差须放宽到 0.05 Tril 才成立——这本身说明 “roughly” 未定义精度。 -/
-- @source 14,319,555,591
def fveEquityValueRounds (sharesBil tol : ℚ) (_h : sharesBil = impliedSharesBil) : Prop :=
  Within (fveEquityTril sharesBil) fveEquityTrilPrinted tol

/- ───────── 10. DCF 输入缺失 → 公允价值不可复算 ───────── -/

/-- 方法论描述了三阶段 DCF（id 2569-2618）、WACC（id 2614-2617）与永续公式（id 2601-2607），
    但报告未印出任何 WACC、自由现金流、阶段年数或终值参数。
    因此 130 美元与 3.2 万亿美元无法由印刷输入复算，只能作为报告结论记录。 -/
def printedWacc : Option ℚ := none
def printedStageLengths : Option (ℕ × ℕ) := none
def printedFreeCashFlows : Option (List ℚ) := none

/-- 事实性命题（由编码直接成立）：折现率与现金流序列在证据中缺失。 -/
def dcfInputsAbsent : Prop :=
  printedWacc = none ∧ printedStageLengths = none ∧ printedFreeCashFlows = none

/-- 欠定性：130 美元可由多组 (EPS, 倍数) 解释，报告未指明其唯一组合，
    故 “29 倍/24 倍” 与预测表不能互为验证。 -/
def FveDecomposition (eps multiple : ℚ) : Prop := fairValue = eps * multiple

def fveMultipleUnderdetermined : Prop :=
  OpenQuestion (fun p : ℚ × ℚ => FveDecomposition p.1 p.2) (fun p => p.2 = printedFy26Multiple)

/- ───────────────────────── 11. 结论性前提 ───────────────────────── -/

/-- 报告把 130 美元称为“maintain”，而 2024-11-21 的旧值为 105 美元（id 871-872）；
    2025-02-27 的说明未重述估值日期变更，属报告自述结论，不作算术检验。 -/
-- @source 88,555,871,872
def priorFairValue : ℚ := printed 10500 100

def fairValueRaisedSincePrior : Prop := priorFairValue < fairValue

end NVDA.Morningstar20250227

/- ───────────────────────── 证明 ───────────────────────── -/

namespace NVDA.Morningstar20250227

open ResearchCore.Finance
open ResearchCore.ForecastRules
open ResearchCore.SourceAudit

/- 说明：
   `StarBandLink`、`ComparableClaim`、`TableAppliesToFve`、`FveDecomposition`、
   `StatedMultiplesHold`、`StatedMultiplesWithin` 是带自由参数的关系定义。
   这里不给它们作重言式证明，而是给出由印刷数字决定的真实实例（成立或不成立）。
   带 `tol` 的命题同理：证据只给出印刷容差，定理按具体容差取实例。 -/

/- 证据：131.28/130 = 1.009846…，与 1.01 相差 < 0.005。 -/
theorem priceToFveRoundsToPrinted_at_005 : priceToFveRoundsToPrinted (1 / 200) := by
  unfold priceToFveRoundsToPrinted Within lastPrice fairValue printedPriceToFve printed
  simp only [abs_le]
  norm_num

/- 183→222 为 21.31%，222→249 为 12.16%，均落在印刷值 1 个百分点以内。 -/
theorem dcStepGrowthConsistent_at_1pp : dcStepGrowthConsistent 1 := by
  unfold dcStepGrowthConsistent growthPercent Within dcFy26 dcFy27 dcFy28 printed
  simp only [abs_le]
  norm_num

/- 183 × 1.29² = 304.53 ≠ 249，故印刷 CAGR 声明为假。 -/
theorem dcCagrClaimHolds_neg : ¬ dcCagrClaimHolds := by
  unfold dcCagrClaimHolds dcFy26 dcFy28 dcCagrPrinted printed
  norm_num

theorem dcCagrClaimRefuted_proof : dcCagrClaimRefuted := dcCagrClaimHolds_neg

/- 下界 183 × 1.29² = 304.53 已超过终点 249，故任何 high 都救不回该复合带。 -/
theorem dcCagrBandRefuted_proof (high : ℚ) : dcCagrBandRefuted high := by
  intro h
  rcases h with ⟨_, _, _, _, hlow, _⟩
  have bad : ¬ (dcFy26 * (1 + dcCagrPrinted) ^ 2 ≤ dcFy28) := by
    unfold dcFy26 dcFy28 dcCagrPrinted printed
    norm_num
  exact bad hlow

/- 35.6 × 4 = 142.4，与 142 相差 0.4 ≤ 0.5。 -/
theorem dcRunRateRounds_at_half : dcRunRateRounds (1 / 2) := by
  unfold dcRunRateRounds Within dcJan25Quarter dcRunRatePrinted printed
  simp only [abs_le]
  norm_num

/- 星级带（冻结定义下的真实算术）：
   `veryHighDiscount = printed 50 100 = 0.5`，而 `StarBandLink` 又把 disc 再除以 100，
   所以 NVDA 一行为 130 × (1 − 0.005) = 129.35 ≠ 65，130 × (1 + 0.0075) = 130.975 ≠ 227.5。
   AMD/INTC/QCOM 同理（140×0.996=139.44≠84，21×0.995=20.895≠10.5，180×0.996=179.28≠108）。
   因此 `starBandsExact` 按冻结文本为假，这里证明其否定。 -/
theorem nvdaStarBandLink_neg :
    ¬ StarBandLink fairValue nvdaFiveStar nvdaOneStar veryHighDiscount veryHighPremium := by
  intro h
  have h5 : nvdaFiveStar = fairValue * (1 - veryHighDiscount / 100) := h.1
  have bad : ¬ (nvdaFiveStar = fairValue * (1 - veryHighDiscount / 100)) := by
    unfold nvdaFiveStar fairValue veryHighDiscount printed
    norm_num
  exact bad h5

theorem starBandsExact_neg : ¬ starBandsExact := by
  intro h
  exact nvdaStarBandLink_neg h.1

/- 同一关系在“折价/溢价以百分点计”的读法下成立（130×0.5=65，130×1.75=227.5）；
   这只是关系定义的成立实例，不是对报告口径的额外前提。 -/
theorem nvdaStarBandLink_percentInstance :
    StarBandLink fairValue nvdaFiveStar nvdaOneStar (veryHighDiscount * 100) (veryHighPremium * 100) := by
  unfold StarBandLink fairValue nvdaFiveStar nvdaOneStar veryHighDiscount veryHighPremium printed
  refine ⟨by norm_num, by norm_num⟩

theorem nvdaNotFiveStarByRule_proof : nvdaNotFiveStarByRule := by
  unfold nvdaNotFiveStarByRule lastPrice nvdaFiveStar printed
  norm_num

theorem nvdaNotOneStarByRule_proof : nvdaNotOneStarByRule := by
  unfold nvdaNotOneStarByRule nvdaOneStar lastPrice printed
  norm_num

/- 预测表即表中数字本身：该实例成立（仅是“采用预测表”的显式前提）。 -/
theorem tableAppliesToFve_instance : TableAppliesToFve estFy26Eps estFy27Eps := ⟨rfl, rfl⟩

/- 130/4.35 = 29.885… ≠ 29。 -/
theorem statedMultiplesHold_neg : ¬ StatedMultiplesHold estFy26Eps estFy27Eps := by
  intro ⟨p, _⟩
  have np : ¬ (fairValue / estFy26Eps = printedFy26Multiple) := by
    unfold fairValue estFy26Eps printedFy26Multiple printed
    norm_num
  exact np p

theorem statedMultiplesConflict_proof (eps26 eps27 : ℚ) (h : TableAppliesToFve eps26 eps27) :
    statedMultiplesConflict eps26 eps27 h := by
  unfold statedMultiplesConflict
  intro hs
  have hs' : StatedMultiplesHold estFy26Eps estFy27Eps := by
    unfold StatedMultiplesHold at hs
    unfold StatedMultiplesHold
    rw [h.1, h.2] at hs
    exact hs
  exact statedMultiplesHold_neg hs'

/- 130/4.35 与 29 相差 0.885 > 0.5：差异不是四舍五入。 -/
theorem statedMultiplesWithin_neg : ¬ StatedMultiplesWithin estFy26Eps estFy27Eps (1 / 2) := by
  intro ⟨p, _⟩
  unfold Within at p
  have hle := (abs_le.mp p).2
  have hgt : (1 / 2 : ℚ) < fairValue / estFy26Eps - printedFy26Multiple := by
    unfold fairValue estFy26Eps printedFy26Multiple printed
    norm_num
  linarith

theorem statedMultiplesOutsideRounding_half (eps26 eps27 : ℚ)
    (h : TableAppliesToFve eps26 eps27) :
    statedMultiplesOutsideRounding eps26 eps27 (1 / 2) h := by
  unfold statedMultiplesOutsideRounding
  intro hs
  have hs' : StatedMultiplesWithin estFy26Eps estFy27Eps (1 / 2) := by
    unfold StatedMultiplesWithin at hs
    unfold StatedMultiplesWithin
    rw [h.1, h.2] at hs
    exact hs
  exact statedMultiplesWithin_neg hs'

/- 两张表的 basis 标签不同（Historical Summary / Analyst Summary）。 -/
theorem comparableClaim_refuted : ¬ ComparableClaim histFy24Claim estFy24Claim := by
  intro ⟨hb, _, _⟩
  exact absurd hb (by decide)

theorem fy24NetIncomeNotComparable_proof : fy24NetIncomeNotComparable := by
  unfold fy24NetIncomeNotComparable
  exact comparableClaim_refuted

/- 29.76 Bil = 29,760 Mil ≠ 32,313 Mil。前提只用于触发条件定义，
   结论为印刷金额之差。 -/
theorem fy24NetIncomeConflictGivenSameBasis_proof
    (_hBasis : histFy24Claim.basis = estFy24Claim.basis)
    (_hPeriod : histFy24Claim.period = estFy24Claim.period) :
    fy24NetIncomeConflictGivenSameBasis _hBasis _hPeriod := by
  unfold fy24NetIncomeConflictGivenSameBasis histFy24Claim estFy24Claim
    histFy24NetIncomeBil estFy24NetIncomeMil printed
  norm_num

theorem fy24EbitdaConflictGivenSameBasis_proof : fy24EbitdaConflictGivenSameBasis := by
  unfold fy24EbitdaConflictGivenSameBasis histFy24EbitdaBil estFy24EbitdaMil printed
  norm_num

/- 60.92 Bil = 60,920 Mil 对 60,922 Mil；32.97 Bil = 32,970 Mil 对 32,972 Mil。
   报告未给容差，此处取最小可成立容差 2 USD Mil。 -/
theorem fy24ComparableLinesAgree_at_2 : fy24ComparableLinesAgree 2 := by
  unfold fy24ComparableLinesAgree Within printed
  simp only [abs_le]
  norm_num

/- 39.3/35.1 → 11.96%，43/39.3 → 9.41%。 -/
theorem sequentialGrowthConsistent_at_1pp : sequentialGrowthConsistent 1 := by
  unfold sequentialGrowthConsistent growthPercent Within octQRevenueBil janQRevenueBil
    aprQGuideBil janSeqPrinted aprSeqPrinted printed
  simp only [abs_le]
  norm_num

/- 30.2−28.2=2.0；28.2−18.0=10.2；102+2.0=12.2；
   28.2×0.637=17.9634（与 18.0 差 0.0366）；12.2 与 12.23 差 0.03。 -/
theorem esgBridgeConsistent_at_005 : esgBridgeConsistent (1 / 20) := by
  unfold esgBridgeConsistent Within esgExposure esgManageable esgUnmanageable esgManaged
    esgManagementScore esgGap esgOverall esgRatingPrinted printed
  simp only [abs_le]
  norm_num

/- 3,215.05 Bil = 3.21505 Tril，与 3.22 相差 0.00495 ≤ 0.005。 -/
theorem marketCapRoundsToTril_at_005 : marketCapRoundsToTril (1 / 200) := by
  unfold marketCapRoundsToTril Within marketCapBil marketCapTrilPrinted printed
  simp only [abs_le]
  norm_num

/- 130 × (3215.05/131.28) / 1000 = 3.18373 Tril，与 3.2 相差 0.0163 ≤ 0.05。 -/
theorem fveEquityValueRounds_at_005 (sharesBil : ℚ) (h : sharesBil = impliedSharesBil) :
    fveEquityValueRounds sharesBil (1 / 20) h := by
  subst h
  unfold fveEquityValueRounds fveEquityTril Within impliedSharesBil marketCapBil lastPrice
    fairValue fveEquityTrilPrinted printed
  simp only [abs_le]
  norm_num

theorem dcfInputsAbsent_proof : dcfInputsAbsent := ⟨rfl, rfl, rfl⟩

/- `FveDecomposition` 的真实实例：130 = (130/29)·29。 -/
theorem fveDecomposition_instance : FveDecomposition (130 / 29) 29 := by
  unfold FveDecomposition fairValue printed
  norm_num

/- 130 = (130/29)·29 且 130 = 130·1（倍数 1 ≠ 29）：分解不唯一。 -/
theorem fveMultipleUnderdetermined_proof : fveMultipleUnderdetermined := by
  unfold fveMultipleUnderdetermined OpenQuestion
  refine ⟨⟨(130 / 29, 29), ?_, ?_⟩, ⟨(130, 1), ?_, ?_⟩⟩
  · unfold FveDecomposition fairValue printed
    norm_num
  · unfold printedFy26Multiple
    norm_num
  · unfold FveDecomposition fairValue printed
    norm_num
  · unfold printedFy26Multiple
    norm_num

theorem fairValueRaisedSincePrior_proof : fairValueRaisedSincePrior := by
  unfold fairValueRaisedSincePrior priorFairValue fairValue printed
  norm_num

end NVDA.Morningstar20250227
