import Std

/-!
# NVIDIA（ABCG Research, 2025-06-16）研究与估值模型审计规格
来源在范围内：公司研究报告 + 估值模型（证据行 id|页|文本）。
本文件只陈述待证命题（Prop），不含证明；证明留给后续片段。
单位：除注明外均为百万美元；比率一律用整数（基点/万分比）表达，避免有理数。
-/

namespace NVDA.Audit

/-- DCF 页年度行；capex/dwc 保留报告符号（负数=现金流出）。 -/
structure DcfYear where
  tag    : String
  ebitda : Int
  dep    : Int
  capex  : Int
  dwc    : Int
  fcff   : Int
  disc   : Int

-- @source 711,718,719,725,726,732,733,739,740,746,747,754,757
def d26 : DcfYear := { tag := "2026E", ebitda := 107938, dep := 438, capex := -5551, dwc := -3615, fcff := 99210,  disc := 99210 }
def d27 : DcfYear := { tag := "2027E", ebitda := 143698, dep := 538, capex := -6428, dwc := -5498, fcff := 132311, disc := 117618 }
def d28 : DcfYear := { tag := "2028E", ebitda := 181127, dep := 614, capex := -6221, dwc := -3059, fcff := 172462, disc := 136285 }
def d29 : DcfYear := { tag := "2029E", ebitda := 209624, dep := 647, capex := -5119, dwc := -1753, fcff := 203399, disc := 142883 }
def d30 : DcfYear := { tag := "2030E", ebitda := 233084, dep := 657, capex := -4532, dwc := 279,   fcff := 229488, disc := 143307 }
def d31 : DcfYear := { tag := "2031E", ebitda := 259317, dep := 645, capex := -3765, dwc := 762,   fcff := 256959, disc := 142643 }

/-- 由披露行推出的 FCFF（无税项、无 SBC：报告未给 FCFF 定义）。 -/
def FcffFromLines (y : DcfYear) : Int := y.ebitda - y.dep + y.capex + y.dwc
def FcffIdentity (y : DcfYear) : Prop := FcffFromLines y = y.fcff

-- @source 719,725,726,732,733,739,740,746,747
/-- 六个预测年度的 FCFF 均不能由已披露行复现（差额 876~1314，逐年变动）。 -/
def Claim_FcffNeverReconciles : Prop :=
  ¬ FcffIdentity d26 ∧ ¬ FcffIdentity d27 ∧ ¬ FcffIdentity d28 ∧
  ¬ FcffIdentity d29 ∧ ¬ FcffIdentity d30 ∧ ¬ FcffIdentity d31

-- @source 323,329,719,725,726
def EbitdaIdentity (ebitda ebit dep : Int) : Prop := ebitda = ebit + dep
/-- DCF 的 EBITDA 低于利润表 EBIT，而折旧为正：方向性矛盾。 -/
def Claim_EbitdaBelowEbit : Prop :=
  ¬ EbitdaIdentity 107938 122883 438 ∧ ¬ EbitdaIdentity 143698 163911 538 ∧
  ¬ EbitdaIdentity 181127 207056 614

-- @source 227,757,771,772
/-- 隐含折现率落在 (lo, hi)/1000 区间内。 -/
def ImpliedRateBracket (fcff disc lo hi : Int) : Prop :=
  disc * lo < fcff * 1000 ∧ fcff * 1000 < disc * hi
/-- 2027E 折现隐含约 12.4%~12.5%，与正文 WACC 12.5% 一致。 -/
def Claim_ImpliedRateNear125 : Prop := ImpliedRateBracket 132311 117618 1124 1125
/-- 表列 WACC 13% 与实际折现不符（2027E 若用 13% 折现值将远小于 117,618）。 -/
def Claim_Rate13Rejected : Prop := 117618 * 1130 > 132311 * 1000
/-- 正文 WACC 12.5% 与 DCF 表 WACC 13% 互相矛盾。 -/
def Claim_WaccTextVsTable : Prop := (125 : Int) ≠ 130
/-- 2026E 的 FCFF 未被折现（t=0 约定，报告未说明）。 -/
def Claim_FirstYearUndiscounted : Prop := d26.disc = d26.fcff

-- @source 227,753,755,762
def GordonTV (w g tv fcff : Int) : Prop := (w - g) * tv = fcff * (1000 + g)
/-- 终值既不等于 12.5%/4% 也不等于 13%/4% 的 Gordon 公式值（12.5%/4% 下高约 0.09%）。 -/
def Claim_TvNotGordon : Prop :=
  ¬ GordonTV 125 40 3146817 256959 ∧ ¬ GordonTV 130 40 3146817 256959
/-- 终值折现因子落在 (1.8014, 1.8015)，约 12.5%×5 期；13%×5 期(=1.8424)被排除。 -/
def Claim_TvDiscountFactor : Prop :=
  1746859 * 18014 < 3146817 * 10000 ∧ 3146817 * 10000 < 1746859 * 18015 ∧
  3146817 * 10000 < 1746859 * 18424

-- @source 755,756,762,763,765,766,769
def Claim_DiscountedSum : Prop :=
  99210 + 117618 + 136285 + 142883 + 143307 + 142643 + 1746859 = 2528805
/-- EV = 折现合计 + 现金 相差 1（2,662,553 vs 2,662,552）。 -/
def Claim_EvOffByOne : Prop := 2528805 + 133748 ≠ 2662552
/-- 107.34 确为 EV/股数 四舍五入值。 -/
def Claim_DcfPriceRounding : Prop :=
  24804 * 10734 ≤ 2662552 * 100 ∧ 2662552 * 100 < 24804 * 10735

-- @source 51,769,770,777
/-- DCF 每股价值低于现价，而目标价高于现价：两种方法方向相反。 -/
def Claim_DcfImpliesDownside : Prop := 10734 < 14197 ∧ 17800 > 14197

-- @source 770,773,776,777
/-- 双方法加权（千分比权重）复现 178 的条件。 -/
def TwoMethod (wD wP dcf pe target : Int) : Prop :=
  wD + wP = 1000 ∧ wD * dcf + wP * pe = 1000 * target
/-- 等权重无法得到 178（得 162.17）；报告未披露权重。 -/
def Claim_EqualWeightFails : Prop := ¬ TwoMethod 500 500 10734 21700 17800
/-- 条件定理：任何可行权重都必须满足 wD·10,966 = 3,900,000。 -/
def Claim_WeightsForced : Prop :=
  ∀ wD wP : Int, wD + wP = 1000 → wD * 10734 + wP * 21700 = 1000 * 17800 →
    wD * 10966 = 3900000
/-- 千分比整数权重不存在（DCF 隐含权重约 355.6‰，非整数）：加权值欠定。 -/
def Claim_NoPermilleWeights : Prop := ¬ ∃ wD wP : Int, TwoMethod wD wP 10734 21700 17800

-- @source 273,278,279,289,293,299,323,329,339,344,349,353,363,369,373,379,383,389
structure IS where
  tag  : String
  rev  : Int
  cogs : Int
  gp   : Int
  ebit : Int
  ebt  : Int
  tax  : Int  -- 报告符号：负数=税负（2023A 为 +187 税收益）
  ni   : Int

def i26 : IS :=
  { tag := "2026E", rev := 221410, cogs := 79708, gp := 141703,
    ebit := 122883, ebt := 125397, tax := -17932, ni := 107465 }

def GrossProfitIdentity (s : IS) : Prop := s.rev - s.cogs = s.gp
def EbtIdentity (s : IS) (intExp intInc other : Int) : Prop :=
  s.ebit - intExp + intInc + other = s.ebt
def NetIncomeIdentity (s : IS) : Prop := s.ebt + s.tax = s.ni

-- @source 279,289,293,299,323,329,339,344,349,353,363,369,379,383,389
/-- FY2026E 毛利与税前利润各差 1（四舍五入未标注）；净利润恒等式成立。 -/
def Claim_FY26RoundingBreaks : Prop :=
  ¬ GrossProfitIdentity i26 ∧ ¬ EbtIdentity i26 249 1728 1034 ∧ NetIncomeIdentity i26

-- @source 599,602,607,613,616,620,624,626
def CfoIdentity (ni da dwc cfo : Int) : Prop := ni + da + dwc = cfo
/-- FY2027E 经营现金流差 1（141,864 vs 141,865）；SBC 行为空，故该恒等式即报告口径。 -/
def Claim_Cfo2027OffByOne : Prop := ¬ CfoIdentity 143597 3765 (-5498) 141865

-- @source 686,689,693,694,700,701
/-- 期初/期末现金错位一列：2023A 期初 21,208 减 7,912 得 13,296，后者被标为 2024A 期末，
    而 2024A 期初同为 13,296 ≠ 2023A 期末 21,208。 -/
def Claim_CashRollOffset : Prop := 21208 + (-7912) = 13296 ∧ ¬ ((13296 : Int) = 21208)

-- @source 261,269,404,405,440,476,503,536,581
def bsHeaderCols : Nat := 9
def bsValueCols  : Nat := 8
def ColumnAligned (h v : Nat) : Prop := h = v
/-- 资产负债表表头 9 列（2020A–2028E）但数值仅 8 个：列归属欠定。 -/
def Claim_BalanceSheetMisaligned : Prop := ¬ ColumnAligned bsHeaderCols bsValueCols
-- @source 147,222,410,524,764
/-- 条件命题：若现金 140,162 与长期债务 6,414 归属同一（2025A）列，
    则净现金为 133,748 百万，与正文“近 350 亿”不符（且与 DCF 现金行一致）。 -/
def Claim_NetCashConditional : Prop :=
  ∀ cash debt : Int, cash = 140162 → debt = 6414 →
    cash - debt = 133748 ∧ ¬ (cash - debt = 35000)

-- @source 38,63,213,276,278
/-- “FY2024 收入增长两倍以上/三倍以上”：60,922 < 3×26,974，实际为 2.26 倍。 -/
def Claim_NotTripled : Prop := ¬ ((3 : Int) * 26974 ≤ 60922)
/-- 同一数据的 126% 同比口径自洽（2.255 ≤ 60,922/26,974 < 2.265）。 -/
def Claim_Growth126 : Prop :=
  26974 * 2255 ≤ 60922 * 1000 ∧ 60922 * 1000 < 26974 * 2265

-- @source 65,270,279,280
def Claim_FY26Growth70 : Prop :=
  130497 * 1695 ≤ 221410 * 1000 ∧ 221410 * 1000 < 130497 * 1705
-- @source 216,278,280
/-- FY2024–FY2026 收入 CAGR 落在 [90.6%, 90.7%)，与“约 91%”一致。 -/
def Claim_RevCagr91 : Prop :=
  (60922 * 1906 * 1906 : Int) ≤ 221410 * 1000000 ∧
  221410 * 1000000 < (60922 * 1907 * 1907 : Int)
-- @source 117,119,220
/-- 稀释 EPS CAGR 落在 (89%, 90%)：略低于“90%”的表述（四舍五入后成立）。 -/
def Claim_EpsCagrBelow90 : Prop :=
  (120 * 189 * 189 : Int) < 433 * 10000 ∧ 433 * 10000 < (120 * 190 * 190 : Int)

-- @source 51,119,124
def PeBracket (priceCents epsCents lo hi : Int) : Prop :=
  epsCents * lo ≤ priceCents * 10 ∧ priceCents * 10 < epsCents * hi
def Claim_PE2026 : Prop := PeBracket 14197 433 327 328

-- @source 30,51,52,55
def upsBps (priceCents targetCents : Nat) : Nat :=
  (targetCents - priceCents) * 10000 / priceCents
/-- 25.4% 上行空间在四舍五入意义下成立（25.37%）。 -/
def Claim_Upside254 : Prop :=
  2535 ≤ upsBps 14197 17800 ∧ upsBps 14197 17800 ≤ 2544

-- @source 131,719,765
/-- 表列 FY2026E EV/EBITDA 33.9 与 DCF 页 EV 不相容（隐含约 24.7 倍）。 -/
def Claim_EvEbitdaMismatch : Prop := ¬ (107938 * 339 ≤ 2662552 * 10)

-- @source 30,49,55,73,254
def RatingConsistent (a b : String) : Prop := a = b
/-- 评级口径不一致：Buy vs Overweight；目标价期限亦为“12 个月”vs“YE26”。 -/
def Claim_RatingMismatch : Prop := ¬ RatingConsistent "Buy" "Overweight"

/-!
主要缺口（不构造命题，仅说明不可判定之处）：
1. FCFF 定义缺失（无税项、无 SBC），六年中每一年均不可复现；EBITDA 亦无利润表对应。
2. 加权估值权重、WACC（12.5% vs 13%）、折现时点约定（2026E 未折现）均未披露。
3. 资产负债表 9 列表头对 8 个数值，列归属未定；故净现金、留存收益滚存等跨表检验只能条件化。
4. 2029E–2031E 无利润表/资产负债表支撑，DCF 后三年及终值无法与三表勾稽。
5. 分部收入（~115bn、142% YoY、88%）、80–90% 份额、500 万开发者、$400B+ TAM、
   5 年双位数增长等均为未给来源的前提，本文件不为其构造命题。
6. 现金流量表期初/期末现金错位，且期末行多出一个数值（442,966）。
-/

end NVDA.Audit
