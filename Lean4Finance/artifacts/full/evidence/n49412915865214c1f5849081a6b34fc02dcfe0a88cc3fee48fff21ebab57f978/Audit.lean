import Std

namespace NvdaAudit

/- 范围：证据 182–187 是 POEMS 网站刊载的 NVIDIA 研究报告摘要页（报告日 2025-09-04），
   属公司研究/估值结论，纳入审计范围。但完整模型缺失：没有 FY26e/FY27e 绝对收入、
   EPS、估值方法、现价，也没有 1Q26、3Q25 实际收入。因此目标价 US$185 无法重算，
   “within our expectations” 亦无法验证。下面只审计摘要自身给出的数字之间的算术与
   内部一致性，不补充任何外部数据、股价或新假设。
   页面抓取痕迹（证据 3、278，2026 年）晚于报告日（证据 184），仅作来源日期说明。 -/

structure Inputs where
  tpNew        : Int  -- US$，证据 187
  tpOld        : Int  -- US$，证据 187
  fwdPE10      : Int  -- 前瞻 PE×10，证据 187
  histPE10     : Int  -- 历史平均 PE×10，证据 187
  fy27RevUp    : Int  -- %，证据 187
  fy27PatmiUp  : Int  -- %，证据 187
  q2RevShare   : Int  -- % of FY26e，证据 185
  q2PatmiShare : Int  -- % of FY26e，证据 185
  q2RevYoY     : Int  -- %，证据 185
  q3GuideYoY   : Int  -- %，证据 186
  q3InclH20YoY : Int  -- %，证据 186
  h20TenthsBn  : Int  -- US$0.1bn，证据 186
  q2H20Impact  : Int  -- %，证据 186
  deriving DecidableEq

-- @source 185,186,187
def src : Inputs :=
  { tpNew := 185, tpOld := 145, fwdPE10 := 418, histPE10 := 417,
    fy27RevUp := 24, fy27PatmiUp := 31,
    q2RevShare := 44, q2PatmiShare := 45, q2RevYoY := 56,
    q3GuideYoY := 54, q3InclH20YoY := 64, h20TenthsBn := 35, q2H20Impact := 9 }

/- 1. 目标价上调幅度（自算，不引用作者结论）：40/145 落在 27% 与 28% 之间。 -/
-- @source 187
def tpRaiseBetween27And28 (i : Inputs) : Prop :=
  i.tpOld * 27 < (i.tpNew - i.tpOld) * 100 ∧
  (i.tpNew - i.tpOld) * 100 < i.tpOld * 28

/- 2. 关键内在联系：FY26e 预测“维持不变”而 FY27e 收入 +24%、PATMI +31%，
   目标价上调幅度落在两者之间；即目标价的上调并非由 FY26e 驱动。 -/
-- @source 187
def tpRaiseBetweenUplifts (i : Inputs) : Prop :=
  i.tpOld * (100 + i.fy27RevUp) < i.tpNew * 100 ∧
  i.tpNew * 100 < i.tpOld * (100 + i.fy27PatmiUp)

/- 3. 条件定理：若目标价 = 固定倍数 × FY27e PATMI，且 PATMI 上升 31%，
   则隐含倍数必须下调（185·100 < 145·131）。作者未披露倍数，故仅为条件式。 -/
-- @source 187
def tpImpliesMultipleCompression (i : Inputs) (mOld mNew p : Int) : Prop :=
  0 < p → i.tpOld = mOld * p →
  i.tpNew * 100 = mNew * (100 + i.fy27PatmiUp) * p →
  mNew * (100 + i.fy27PatmiUp) * p < mOld * (100 + i.fy27PatmiUp) * p

/- 4. PATMI 增幅高于收入增幅：方向上意味着利润率扩张，但摘要未给基期利润率，
   扩张幅度不可计算。 -/
-- @source 187
def patmiUpliftAboveRevenue (i : Inputs) : Prop :=
  i.fy27PatmiUp > i.fy27RevUp

/- 5. 前瞻 PE 与历史均值：41.8x 高于 41.7x（方向性），差距 0.1x 不足历史均值的 1%。
   “close to”按本文自定义的 <1% 口径检验。 -/
-- @source 187
def peAboveHistory (i : Inputs) : Prop :=
  i.fwdPE10 > i.histPE10

-- @source 187
def peGapUnderOnePct (i : Inputs) : Prop :=
  100 * (i.fwdPE10 - i.histPE10) < i.histPE10

/- 6. H20 指引的两个同比口径：不含 H20 为 +54%，含约 US$3.5bn 为 ~+64%。
   两者相差 10pp，故隐含上年同期（3Q25）收入基数；该基数摘要未给出，
   只能以条件定理形式写出（结果由作者自身数字推出，非外部数据）。 -/
-- @source 186
def h20BaseEquation (i : Inputs) (base : Int) : Prop :=
  (i.q3InclH20YoY - i.q3GuideYoY) * base = 100 * i.h20TenthsBn

-- @source 186
def h20BaseImplied (i : Inputs) (base : Int) : Prop :=
  0 ≤ base → h20BaseEquation i base → base = 350

/- 7. 增长路径：3Q26e 指引（+54%）低于 2Q26 实际（+56%）；含 H20 口径（~+64%）则高于。
   摘要未给 1Q26，故 2H26e 的加速无法核验。 -/
-- @source 185,186
def q3GuideBelowQ2Actual (i : Inputs) : Prop :=
  i.q3GuideYoY < i.q2RevYoY

-- @source 185,186
def q3InclH20AboveQ2Actual (i : Inputs) : Prop :=
  i.q3InclH20YoY > i.q2RevYoY

/- 8. 2Q26 占 FY26e 的 44%/45%：其余三个季度合计 56%，且 PATMI 占比高于收入占比。
   “within expectations” 缺少 FY26e 绝对值，无法验证。 -/
-- @source 185
def fy26RestSharePct (i : Inputs) : Int :=
  100 - i.q2RevShare

-- @source 185
def q2PatmiShareAboveRevShare (i : Inputs) : Prop :=
  i.q2PatmiShare > i.q2RevShare

-- @source 185
def q2LeavesMoreThanHalfOfYear (i : Inputs) : Prop :=
  2 * (100 - i.q2RevShare) > 100

/- 9. “H20 使 2Q26 收入受 ~9% 影响”的分母歧义：摘要未说明 9% 是对已报告收入还是
   对剔除 H20 后的收入而言，两种读法给出不同的损失金额。 -/
-- @source 186
def q2H20LossOnReportedBase (i : Inputs) (rev2q loss : Int) : Prop :=
  0 < rev2q → 100 * loss = i.q2H20Impact * rev2q

-- @source 186
def q2H20LossOnExH20Base (i : Inputs) (rev2q loss : Int) : Prop :=
  0 < rev2q → 100 * loss = i.q2H20Impact * (rev2q + loss)

/- 10. 欠定性：前瞻 PE 与目标价均无法各自确定价格或方法。
   (a) 同一 41.8x 对应多组（价格, EPS）；(b) 185 可由不同倍数×盈利得到。 -/
-- @source 187
def fwdPENoPrice (i : Inputs) : Prop :=
  ∃ (p1 e1 p2 e2 : Int),
    p1 ≠ p2 ∧ 10 * p1 = i.fwdPE10 * e1 ∧ 10 * p2 = i.fwdPE10 * e2

-- @source 187
def tpNoMethod (i : Inputs) : Prop :=
  ∃ (m1 e1 m2 e2 : Int),
    m1 ≠ m2 ∧ i.tpNew = m1 * e1 ∧ i.tpNew = m2 * e2

/- 主要缺口（不填补）：FY26e/FY27e 绝对收入与 EPS、估值方法与目标倍数、现价、
   1Q26 与 3Q25 基数、H20 9% 的分母定义、FY27e 利润率基期。
   因此 ACCUMULATE 与 US$185 只能作为作者报告结论保留，不构成可验证命题。 -/

end NvdaAudit

namespace NvdaAudit

/- 内部重排工具（仅交换整数乘法的中间因子）。 -/
theorem int_mul_swap (a b c : Int) : a * b * c = a * c * b := by
  rw [Int.mul_assoc, Int.mul_comm b c, ← Int.mul_assoc]

/- 1. 145·27 = 3915 < 4000 < 4060 = 145·28：上调 27.6%，确在 27% 与 28% 之间。 -/
theorem tpRaiseBetween27And28_src : tpRaiseBetween27And28 src := by
  unfold tpRaiseBetween27And28 src
  decide

/- 2. 145·124 = 17980 < 18500 < 18995 = 145·131：上调幅度落在 +24% 与 +31% 之间。 -/
theorem tpRaiseBetweenUplifts_src : tpRaiseBetweenUplifts src := by
  unfold tpRaiseBetweenUplifts src
  decide

/- 3. 条件式：对任意 mOld mNew p 成立。185·100 = 18500 < 18995 = 145·131，
   故若目标价 = 倍数 × PATMI 且 PATMI +31%，则倍数必被压缩。 -/
theorem tpImpliesMultipleCompression_src (mOld mNew p : Int) :
    tpImpliesMultipleCompression src mOld mNew p := by
  unfold tpImpliesMultipleCompression
  intro _ hOld hNew
  have hL : mNew * (100 + src.fy27PatmiUp) * p = src.tpNew * 100 := hNew.symm
  have hR : mOld * (100 + src.fy27PatmiUp) * p = src.tpOld * (100 + src.fy27PatmiUp) := by
    rw [int_mul_swap, hOld]
  rw [hL, hR]
  decide

/- 4. 31 > 24：PATMI 增幅高于收入增幅（方向性利润率扩张）。 -/
theorem patmiUpliftAboveRevenue_src : patmiUpliftAboveRevenue src := by
  unfold patmiUpliftAboveRevenue src
  decide

/- 5. 418 > 417；且 100·(418−417) = 100 < 417，即差距 0.1x < 历史均值的 1%。 -/
theorem peAboveHistory_src : peAboveHistory src := by
  unfold peAboveHistory src
  decide

theorem peGapUnderOnePct_src : peGapUnderOnePct src := by
  unfold peGapUnderOnePct src
  decide

/- 6. h20BaseEquation 是参数化关系；这里给出作者数字所推出的实例与唯一解。
   (64−54)·350 = 3500 = 100·35，故隐含 3Q25 基数（十亿美元单位）为 350。 -/
theorem h20BaseEquation_src_350 : h20BaseEquation src 350 := by
  unfold h20BaseEquation src
  decide

theorem h20BaseImplied_src (base : Int) : h20BaseImplied src base := by
  unfold h20BaseImplied h20BaseEquation
  intro _ h
  have h' : (64 - 54) * base = 100 * 35 := h
  omega

/- 7. 54 < 56 而 64 > 56。 -/
theorem q3GuideBelowQ2Actual_src : q3GuideBelowQ2Actual src := by
  unfold q3GuideBelowQ2Actual src
  decide

theorem q3InclH20AboveQ2Actual_src : q3InclH20AboveQ2Actual src := by
  unfold q3InclH20AboveQ2Actual src
  decide

/- 8. 45 > 44；其余三季合计 56%，2·56 = 112 > 100。 -/
theorem fy26RestSharePct_src : fy26RestSharePct src = 56 := by
  unfold fy26RestSharePct src
  decide

theorem q2PatmiShareAboveRevShare_src : q2PatmiShareAboveRevShare src := by
  unfold q2PatmiShareAboveRevShare src
  decide

theorem q2LeavesMoreThanHalfOfYear_src : q2LeavesMoreThanHalfOfYear src := by
  unfold q2LeavesMoreThanHalfOfYear src
  decide

/- 9. q2H20LossOnReportedBase / q2H20LossOnExH20Base 是参数化关系，不是可证命题。
   先给出各自的实例（两种分母读法给出不同损失金额）：
   读法 A（分母=已报告收入）：rev = 900, loss = 81（100·81 = 9·900）。
   读法 B（分母=剔除 H20 后收入）：rev = 91, loss = 9（100·9 = 9·(91+9)）。 -/
theorem q2H20LossOnReportedBase_src : q2H20LossOnReportedBase src 900 81 := by
  unfold q2H20LossOnReportedBase src
  decide

theorem q2H20LossOnExH20Base_src : q2H20LossOnExH20Base src 91 9 := by
  unfold q2H20LossOnExH20Base src
  decide

/- 两种读法不可能同时成立，故 9% 的分母确实歧义：
   由 100·loss = 9·rev 与 100·loss = 9·(rev + loss) 得 9·rev = 0，与 rev > 0 矛盾。 -/
theorem q2H20DenominatorMatters (rev loss : Int) (hr : 0 < rev) :
    ¬ (q2H20LossOnReportedBase src rev loss ∧ q2H20LossOnExH20Base src rev loss) := by
  intro ⟨h1, h2⟩
  have a : 100 * loss = 9 * rev := h1 hr
  have b : 100 * loss = 9 * (rev + loss) := h2 hr
  omega

/- 10. 同一 41.8x 对应不同（价格, EPS）：418 = 41.8·10，836 = 41.8·20。 -/
theorem fwdPENoPrice_src : fwdPENoPrice src := by
  unfold fwdPENoPrice
  exact ⟨418, 10, 836, 20, by decide, by decide, by decide⟩

/- 185 = 5·37 = 37·5：目标价可由不同倍数 × 盈利得到，方法未定。 -/
theorem tpNoMethod_src : tpNoMethod src := by
  unfold tpNoMethod
  exact ⟨5, 37, 37, 5, by decide, by decide, by decide⟩

end NvdaAudit
