import ResearchCore.SourceAudit
import ResearchCore.RoundedEvidence

set_option autoImplicit false

namespace NVDAReportAudit
open ResearchCore.SourceAudit ResearchCore.Finance ResearchCore.RoundedEvidence

/- 范围说明：本件为 YCharts 数据报表（2025-08-27），并非作者自建的估值模型。
   报表只给出 Price Target、评级与比率，未给出推导过程；因此多数估值环节属于欠定。
   金额单位 USD billion（十亿美元），价格与每股数据为 USD/share，百分比按印刷值。
   所有 halfWidth 仅取印刷精度的半个末位，不是压力假设。 -/

structure Basis where
  entity : String
  currency : Currency
  scale : Scale
  asOf : String
  deriving DecidableEq, Repr

def reportBasis : Basis := ⟨"NVIDIA Corp.", .usd, .billion, "Aug. 27, 2025"⟩

/-- 印刷数值：值、显示精度半宽、来源锚点。 -/
structure Printed where
  value : ℚ
  halfWidth : ℚ
  source : String

/-- y = x * k 的三格检验：x 为基数，k 为因子，y 为报告输出。 -/
def cellsOf (x k y : Printed) : Cells :=
  ⟨x.value, y.value, k.value, x.halfWidth, y.halfWidth, k.halfWidth⟩

def Compatible (x k y : Printed) : Prop := Feasible (cellsOf x k y)
def Conflict (x k y : Printed) : Prop := MinimalConflict (cellsOf x k y)

-- @source 284
def price : Printed := ⟨181.77, 0.005, "Price - Aug. 26, 2025"⟩
-- @source 293
def mktCap : Printed := ⟨4433, 0.5, "Market Cap 4.433T, 换算为 USD billion"⟩
-- @source 50
def ttmRevenue : Printed := ⟨148.52, 0.005, "Revenue TTM"⟩
-- @source 157
def ttmFCF : Printed := ⟨72.06, 0.005, "Free Cash Flow TTM"⟩
-- @source 392
def psTTM : Printed := ⟨30.27, 0.005, "PS Ratio TTM"⟩
-- @source 402
def pfcfTTM : Printed := ⟨62.39, 0.005, "Price/FCF TTM"⟩
-- @source 387
def peTTM : Printed := ⟨58.64, 0.005, "PE Ratio TTM"⟩
-- @source 86
def epsBasicTTM : Printed := ⟨3.133, 0.0005, "EPS Basic TTM"⟩
-- @source 98
def epsDilTTM : Printed := ⟨3.10, 0.005, "EPS Diluted TTM"⟩
-- @source 258
def eps2026E : Printed := ⟨4.366, 0.0005, "Estimates EPS 2026"⟩
-- @source 432
def fwdPE : Printed := ⟨41.64, 0.005, "P/E Forward"⟩
-- @source 73
def ni2025 : Printed := ⟨72.88, 0.005, "Net Income 2025"⟩
-- @source 128
def eq2025 : Printed := ⟨79.33, 0.005, "Shareholders Equity 2025"⟩
-- @source 127
def eq2024 : Printed := ⟨42.98, 0.005, "Shareholders Equity 2024"⟩
-- @source 228
def roe2025 : Printed := ⟨1.192, 0.0005, "Return on Equity 2025, 119.2% 化为小数"⟩
-- @source 181
def dpsTTM : Printed := ⟨0.04, 0.005, "Dividend Per Share TTM"⟩
-- @source 3
def divYield : Printed := ⟨0.0002, 0.00005, "Dividend Yield 0.02% 化为小数"⟩

/- 1. 资产负债表恒等式：三个列均满足 Assets = Liabilities + Equity（USD billion）。 -/
-- @source 112,118,127
def balanceIdentity2024 : Prop := 65.73 = 22.75 + 42.98
-- @source 113,119,128
def balanceIdentity2025 : Prop := 111.60 = 32.27 + 79.33
-- @source 114,120,129
def balanceIdentityLastQtr : Prop := 125.25 = 41.41 + 83.84
def balanceSheetIdentitiesHold : Prop :=
  balanceIdentity2024 ∧ balanceIdentity2025 ∧ balanceIdentityLastQtr

/- 2. 股东回报收益率的可加性：股息率 + 回购率 = 净派息率（债务偿还率不计入）。 -/
-- @source 3,5,7
def payoutAdditivity : Prop := 0.02 + 0.89 = 0.91

/- 3. 核心不一致：表头市值与 TTM 市销率、TTM 市现率所隐含的市值不一致。
   目标不等式：4433 + 0.5 < (148.52 - 0.005) * (30.27 - 0.005)。 -/
def marketCapConflictsWithPS : Prop := Conflict ttmRevenue psTTM mktCap
def marketCapConflictsWithPFCF : Prop := Conflict ttmFCF pfcfTTM mktCap

/- 4. 定义冲突：第7页定义 ROE = Net Income / Shareholders' Equity（时点口径），
   但 2025 年印刷值 119.2% 与该口径不相容。 -/
-- @source 687,228,73,128
def roeConflictsWithPrintedDefinition : Prop := Conflict eq2025 roe2025 ni2025

/- 5. 同一 ROE 与 ROA 在“期初期末平均”分母下可复现（仅说明口径，不构成作者主张）。 -/
-- @source 228,215,112,113
def averageBasisReconciles : Prop :=
  Includes (around 1.192 (1/2000) (by norm_num)) (72.88 / ((42.98 + 79.33) / 2)) ∧
  Includes (around 0.8220 (1/20000) (by norm_num)) (72.88 / ((65.73 + 111.60) / 2))

/- 6. TTM 市盈率与摊薄 EPS 相容，与基本 EPS 不相容。 -/
def ttmPECompatibleWithDiluted : Prop := Compatible epsDilTTM peTTM price
def ttmPEConflictsWithBasic : Prop := Conflict epsBasicTTM peTTM price

/- 7. 前瞻市盈率与 2026 年 EPS 估计在显示精度内相容。 -/
def forwardPECompatible : Prop := Compatible eps2026E fwdPE price

/- 8. 股息率与 TTM 每股股息、股价在显示精度内相容。 -/
def dividendYieldCompatible : Prop := Compatible price divYield dpsTTM

/- 9. 季度 EPS 估计之和不等于所列年度 EPS 估计；期间标签未说明财年/日历年对齐，
   故只能否定可加性，不能推断缺口归属。 -/
-- @source 253,254,255,256,258,259,257
def quarterlySumIsNotAnnual : Prop :=
  ¬(1.194 + 1.372 + 1.420 + 1.480 = 4.366) ∧
  ¬(1.194 + 1.372 + 1.420 + 1.480 + 1.414 = 6.038)

/- 10. 目标价 194.22 无法由任何印刷倍数 × 印刷 EPS 得到（欠定：未给出推导）。 -/
-- @source 286,432,387,86,98,258,259
def printedPairs : List (ℚ × ℚ) :=
  [(41.64, 4.366), (41.64, 6.038), (58.64, 3.10), (58.64, 3.133)]
def targetNotFromPrintedPairs : Prop := ∀ p ∈ printedPairs, 194.22 ≠ p.1 * p.2

/- 11. 欠定条件式：报表未列示股数。若 市值 = 股价 × 股数，则股数被唯一确定为商；
   该股数与摊薄/基本加权股数的关系无法从本件判定。 -/
def sharesConditional (cap price shares : ℚ) : Prop :=
  price ≠ 0 → cap = price * shares → shares = cap / price

/- 主要缺口（不作命题）：
   · 未披露任何股数或现金，EV/Assets(20.86) 与 EV < 市值隐含的净现金均无法核对；
   · PEG Forward(0.8586) 所需增长率未给出；
   · EV/EBIT 与 EV/Revenue 相互一致，但与表头市值不同源，未断言其正确性；
   · 季度列与年度列的财年映射、TTM 与 2025 列的口径差异均未说明；
   · Consensus Rating(Buy) 与 Y-Rating(Neutral) 来自不同来源，评级规则未给出；
   · 数据未经审计（id 493, 738），故全部数值仅作为报告值而非已核实事实。 -/

end NVDAReportAudit

namespace NVDAReportAudit
open ResearchCore.SourceAudit ResearchCore.Finance ResearchCore.RoundedEvidence

/- Evidence. `Conflict` is `MinimalConflict`; it holds as soon as the smallest
   admissible product x·k lies strictly above the largest admissible printed
   output y (the upper-gap half of `SourceAudit.separated`). Every numeric side
   condition below is closed rational arithmetic, discharged by the kernel. -/
private theorem minimalConflict_of_lower_gap (t : Cells)
    (hda : 0 ≤ t.da) (hdb : 0 ≤ t.db) (hdc : 0 ≤ t.dc)
    (ha : 0 < t.a - t.da) (hb : 0 < t.b - t.db) (hc : 0 < t.c - t.dc)
    (gap : t.b + t.db < (t.a - t.da) * (t.c - t.dc)) : MinimalConflict t := by
  have pa : 0 < t.a := by linarith
  have pb : 0 < t.b := by linarith
  have pc : 0 < t.c := by linarith
  have ia : inside t.a t.da t.a := ⟨by linarith, by linarith⟩
  have ib : inside t.b t.db t.b := ⟨by linarith, by linarith⟩
  have ic : inside t.c t.dc t.c := ⟨by linarith, by linarith⟩
  refine ⟨?_, ⟨t.a, t.b, t.c, ia, ib, ic⟩, ⟨t.b / t.c, div_pos pb pc, ib, ic, ?_⟩,
    ⟨t.a * t.c, mul_pos pa pc, ia, ic, rfl⟩, ⟨t.b / t.a, div_pos pb pa, ia, ib, ?_⟩⟩
  · rintro ⟨x, y, k, hbox, heq⟩
    rcases hbox with ⟨⟨xl, _⟩, ⟨_, yh⟩, ⟨kl, _⟩⟩
    have hmul : (t.a - t.da) * (t.c - t.dc) ≤ x * k :=
      mul_le_mul xl kl (le_of_lt hc) (le_trans (le_of_lt ha) xl)
    linarith
  · rw [div_mul_cancel₀ _ (ne_of_gt pc)]
  · rw [mul_div_cancel₀ _ (ne_of_gt pa)]

/- 1. Balance-sheet identities (USD billion).
   NOTE. The unannotated decimal literals of the frozen text elaborate at the
   default scientific-literal instance, i.e. `Float`, not `ℚ`. The three
   identities therefore state IEEE-754 equalities of `Float`. For 2025 and for
   the last quarter the kernel evaluates the sum to exactly the printed total.
   For 2024 it does not: 22.75 + 42.98 is not the double nearest 65.73, so the
   proposition is false as elaborated (the identity holds only over `ℚ`).
   Per the instructions the refutation is proved instead. -/
theorem balanceIdentity2024_refuted : ¬ balanceIdentity2024 := by
  unfold balanceIdentity2024; decide +kernel
theorem balanceIdentity2025_holds : balanceIdentity2025 := by
  unfold balanceIdentity2025; decide +kernel
theorem balanceIdentityLastQtr_holds : balanceIdentityLastQtr := by
  unfold balanceIdentityLastQtr; decide +kernel
theorem balanceSheetIdentitiesHold_refuted : ¬ balanceSheetIdentitiesHold := by
  intro h
  exact balanceIdentity2024_refuted h.1

/- 2. Dividend yield + buyback yield = net payout yield (Float arithmetic). -/
theorem payoutAdditivity_holds : payoutAdditivity := by
  unfold payoutAdditivity; decide +kernel

/- 3. Header market cap is not reproducible from the printed TTM ratios:
   148.515·30.265 = 4494.80 > 4433.5 and 72.055·62.385 = 4495.15 > 4433.5. -/
theorem marketCapConflictsWithPS_holds : marketCapConflictsWithPS := by
  unfold marketCapConflictsWithPS Conflict
  exact minimalConflict_of_lower_gap (cellsOf ttmRevenue psTTM mktCap)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel)
theorem marketCapConflictsWithPFCF_holds : marketCapConflictsWithPFCF := by
  unfold marketCapConflictsWithPFCF Conflict
  exact minimalConflict_of_lower_gap (cellsOf ttmFCF pfcfTTM mktCap)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel)

/- 4. Printed ROE 119.2% is incompatible with NI/Equity: 79.325·1.1915 = 94.52 > 72.885. -/
theorem roeConflictsWithPrintedDefinition_holds : roeConflictsWithPrintedDefinition := by
  unfold roeConflictsWithPrintedDefinition Conflict
  exact minimalConflict_of_lower_gap (cellsOf eq2025 roe2025 ni2025)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel)

/- 5. Both average-denominator ratios fall inside their printed bands (here the
   literals are forced to `ℚ` by `around : ℚ → ℚ → …`). -/
theorem averageBasisReconciles_holds : averageBasisReconciles := by
  unfold averageBasisReconciles
  constructor
  · dsimp [Includes, around]
    constructor <;> decide +kernel
  · dsimp [Includes, around]
    constructor <;> decide +kernel

/- 6. TTM P/E 58.64 is consistent with diluted EPS 3.10 (k = 181.77/3.10 ∈ [58.635, 58.645])
      and inconsistent with basic EPS 3.133 (3.1325·58.635 = 183.67 > 181.775). -/
theorem ttmPECompatibleWithDiluted_holds : ttmPECompatibleWithDiluted := by
  unfold ttmPECompatibleWithDiluted Compatible
  refine ⟨3.10, 181.77, 181.77 / 3.10, ?_, ?_⟩
  · dsimp [InBox, inside, cellsOf]
    refine ⟨⟨?_, ?_⟩, ⟨?_, ?_⟩, ⟨?_, ?_⟩⟩ <;> decide +kernel
  · decide +kernel
theorem ttmPEConflictsWithBasic_holds : ttmPEConflictsWithBasic := by
  unfold ttmPEConflictsWithBasic Conflict
  exact minimalConflict_of_lower_gap (cellsOf epsBasicTTM peTTM price)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel)

/- 7. Forward P/E: 4.3658·41.635 = 181.770083 ∈ [181.765, 181.775]. -/
theorem forwardPECompatible_holds : forwardPECompatible := by
  unfold forwardPECompatible Compatible
  refine ⟨4.3658, 4.3658 * 41.635, 41.635, ?_, rfl⟩
  dsimp [InBox, inside, cellsOf]
  refine ⟨⟨?_, ?_⟩, ⟨?_, ?_⟩, ⟨?_, ?_⟩⟩ <;> decide +kernel

/- 8. Dividend yield: 181.77·0.0002 = 0.036354 ∈ [0.035, 0.045]. -/
theorem dividendYieldCompatible_holds : dividendYieldCompatible := by
  unfold dividendYieldCompatible Compatible
  refine ⟨181.77, 181.77 * 0.0002, 0.0002, ?_, rfl⟩
  dsimp [InBox, inside, cellsOf]
  refine ⟨⟨?_, ?_⟩, ⟨?_, ?_⟩, ⟨?_, ?_⟩⟩ <;> decide +kernel

/- 9. Quarterly estimates sum to 5.466 (resp. 6.880), not to the listed annual figure. -/
theorem quarterlySumIsNotAnnual_holds : quarterlySumIsNotAnnual := by
  unfold quarterlySumIsNotAnnual
  constructor <;> decide +kernel

/- 10. No printed (multiple, EPS) pair reproduces the 194.22 target. -/
theorem targetNotFromPrintedPairs_holds : targetNotFromPrintedPairs := by
  unfold targetNotFromPrintedPairs
  intro p hp
  simp [printedPairs] at hp
  rcases hp with rfl | rfl | rfl | rfl <;> decide +kernel

/- 11. Under the stated hypothesis the share count is forced to be the quotient. -/
theorem sharesConditional_holds (cap price shares : ℚ) : sharesConditional cap price shares := by
  unfold sharesConditional
  intro hp h
  symm
  rw [div_eq_iff hp, h, mul_comm]

end NVDAReportAudit
