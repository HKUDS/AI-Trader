module
public import ResearchCore.JointResearch
public import ReportModels.OtherReports
public import ReportModels.NovemberGlobal
@[expose] public section
set_option autoImplicit false
set_option maxHeartbeats 1800000
namespace ReportModels.Joint
open ResearchCore.JointResearch ResearchCore.SourceAudit ResearchCore.ReportRoutes
open ReportModels

def p0 : Note := ⟨.phillip, 20230321, none, 315, none, 10, "BUY"⟩
def p1 : Note := ⟨.phillip, 20230529, none, 440, some 315, 10, "ACCUMULATE"⟩
def p2 : Note := ⟨.phillip, 20230828, none, 645, some 440, 10, "BUY"⟩
def p3 : Note := ⟨.phillip, 20231127, none, 685, some 645, 10, "BUY"⟩
def p4 : Note := ⟨.phillip, 20240223, none, 970, some 685, 10, "BUY"⟩
def p5 : Note := ⟨.phillip, 20240530, none, 1400, some 970, 10, "BUY"⟩
def p6 : Note := ⟨.phillip, 20240830, none, 155, some 140, 1, "BUY"⟩
def p7 : Note := ⟨.phillip, 20241122, none, 160, some 155, 1, "ACCUMULATE"⟩
def p8 : Note := ⟨.phillip, 20250108, none, 160, some 160, 1, "ACCUMULATE"⟩
def p9 : Note := ⟨.phillip, 20250304, none, 130, some 160, 1, "ACCUMULATE"⟩
def p10 : Note := ⟨.phillip, 20250602, none, 145, some 130, 1, "ACCUMULATE"⟩
def p11 : Note := ⟨.phillip, 20250904, none, 185, some 145, 1, "ACCUMULATE"⟩
def p12 : Note := ⟨.phillip, 20251124, none, 200, some 185, 1, "ACCUMULATE"⟩
def p13 : Note := ⟨.phillip, 20260302, none, 220, some 200, 1, "BUY"⟩
def p14 : Note := ⟨.phillip, 20260525, none, 285, some 220, 1, "BUY"⟩
def p15 : Note := ⟨.phillip, 20260831, none, 300, some 285, 1, "BUY"⟩
def p16 : Note := ⟨.phillip, 20261123, none, 225, some 300, 1, "BUY"⟩
def may : Note := ⟨.dbs, 20260525, some 20260521, 250, none, 1, "BUY"⟩
def nov : Note := ⟨.dbs, 20261118, some 20261120, 200, none, 1, "BUY"⟩
def sequence : List Note := [p0, p1, p2, p3, p4, p5, p6, p7, p8, p9, p10, p11, p12, p13, p14, p15, p16]
def r0 : Reading := ⟨44062, 21⟩
def r1 : Reading := ⟨90805, 44⟩
def r2 : Reading := ⟨147811, 72⟩
def r3 : Reading := ⟨215938, 101⟩
def r4 : Reading := ⟨81615, 24⟩
def r5 : Reading := ⟨177837, 46⟩
def r6 : Reading := ⟨293681, 70⟩
def labels : List String := ["Downgraded", "Upgraded", "Maintained", "Maintained", "Maintained", "Maintained", "Downgraded", "Maintained", "Maintained", "Maintained", "Maintained", "Maintained", "Upgraded", "Maintained", "Maintained", "Maintained"]
def quarterOnly : Reading := ⟨46743,44⟩

def chain : List Note → Bool
  | [] => true
  | [_] => true
  | a::b::rest => transition a b && chain (b::rest)

def labelCheck (a b : Note) (label : String) : Bool :=
  if a.rating = b.rating then label == "Maintained"
  else if a.rating = "ACCUMULATE" ∧ b.rating = "BUY" then label == "Upgraded"
  else if a.rating = "BUY" ∧ b.rating = "ACCUMULATE" then label == "Downgraded"
  else false

def labelChain : List Note → List String → Bool
  | [_], [] => true
  | a::b::rest, name::names => labelCheck a b name && labelChain (b::rest) names
  | _, _ => false

theorem rating_labels : labelChain sequence labels = true := by decide +kernel

theorem higher_target_with_downgrade :
    adjusted p0 < adjusted p1 ∧ labelCheck p0 p1 "Downgraded" = true ∧
    adjusted p6 < adjusted p7 ∧ labelCheck p6 p7 "Downgraded" = true := by decide +kernel

theorem phillip_linked : chain sequence = true := by decide +kernel
theorem split_link : transition p5 p6 = true ∧ p5.target = 1400 ∧ p6.prior = some 140 := by
  decide +kernel
theorem unadjusted_fails : transition {p5 with split := 1} p6 = false := by decide +kernel
theorem sidebar_fails : transition {p3 with target := 6685} p4 = false ∧ transition p3 p4 = true := by
  decide +kernel
theorem bridge_required :
    transition p10 p13 = false ∧ chain [p10,p11,p12,p13] = true := by decide +kernel

theorem cross_broker_not_revision : transition may p14 = false ∧ transition nov p16 = false := by
  decide +kernel
theorem cannot_use_later_close :
    online 20261118 nov = false ∧ online 20261120 nov = true ∧ online 20261120 p16 = false := by
  decide +kernel

/-- These are relative revisions of forecasts. Do not chain a PATMI number
    across a fiscal reset or turn June's approximate cut into a hard observation. -/
def fy26Sales : ℚ := (1 + PhillipRamp.src_salesDelta / 100) * (1 + 4/100)
def fy26Profit (juneCut : ℚ) :=
  (1 + PhillipRamp.src_profitDelta/100)*(1-juneCut/100)*(1+10/100)

theorem june_cut_iff (cut : ℚ) :
    1 < fy26Profit cut ↔ cut < 6700/1067 := by
  unfold fy26Profit PhillipRamp.src_profitDelta
  constructor <;> intro h <;> linarith

theorem fy26_margin (cut : ℚ) (h : 0 ≤ cut) : fy26Profit cut < fy26Sales := by
  unfold fy26Profit fy26Sales PhillipRamp.src_profitDelta PhillipRamp.src_salesDelta
  linarith

theorem nominal_only : fy26Sales = 1092/1000 ∧ fy26Profit 3 = 103499/100000 := by
  decide +kernel

def fy27Sales : ℚ := (1+PhillipRoll.src_salesDelta/100)*(1+11/100)*(1+11/100)
def fy27Profit : ℚ := (1+PhillipRoll.src_profitDelta/100)*(1+17/100)*(1+11/100)
theorem fy27_revisions :
    fy27Sales = 1379952/1000000 ∧ fy27Profit = 1350648/1000000 ∧
    1 < fy27Profit ∧ fy27Profit < fy27Sales := by decide +kernel

/-- Treat 44% as cumulative first half. One shared denominator, then a 4% raise. -/
def old26 : ℚ := 213800 / (104/100)
theorem fy26_joint :
    centerFits r0 old26 ∧ centerFits r1 old26 ∧ centerFits r2 old26 ∧
    centerFits r3 (old26 * (104/100)) ∧ old26 * (104/100) = 213800 := by
  unfold centerFits
  decide +kernel

theorem q2_only_impossible :
    ¬ ∃ v, within r0 v ∧ within quarterOnly v := by
  rintro ⟨v,h,t⟩
  exact (not_lt_of_ge (h.1.trans t.2)) (by decide +kernel)

theorem post_raise_impossible : ¬ ∃ v, within r2 v ∧ within r3 v := by
  rintro ⟨v,h,t⟩
  exact (not_lt_of_ge (t.1.trans h.2)) (by decide +kernel)

/-- In the same-year no-intervening-revision model the 1H denominator
    is either before or after the August raise. -/
def noIntervening (half nine : ℚ) :=
    half = nine ∨ ∃ k : ℚ, 1105/1000 ≤ k ∧ k ≤ 1115/1000 ∧ nine = half*k

theorem august_pre_impossible :
    ¬ ∃ x y k, within r5 x ∧ within r6 y ∧ (1105/1000 : ℚ) ≤ k ∧ y=x*k :=
  gap _ _ _ (by decide +kernel) (by decide +kernel) (by decide +kernel)

theorem august_post_impossible :
    ¬ ∃ v, within r5 v ∧ within r6 v := by
  rintro ⟨v,h,t⟩
  exact (not_lt_of_ge (t.1.trans h.2)) (by decide +kernel)

theorem joint_gap :
    ¬ ∃ x y, within r5 x ∧ within r6 y ∧ noIntervening x y := by
  rintro ⟨x,y,h,t,e | ⟨k,hk,_,he⟩⟩
  · exact august_post_impossible ⟨x,h,e.symm ▸ t⟩
  · exact august_pre_impossible ⟨x,y,k,h,t,hk,he⟩

theorem gap_lower_bound :
    374/10 < lower r5 * (1105/1000) - upper r6 ∧
    lower r5 * (1105/1000) - upper r6 < 375/10 := by decide +kernel

theorem slowdown_needed (x y k : ℚ) (h : within r5 x) (t : within r6 y)
    (hk : 1105/1000 ≤ k) : y < x * k := by
  have ht := mul_le_mul h.1 hk (by norm_num) ((show 0 ≤ lower r5 by decide +kernel).trans h.1)
  exact t.2.trans_lt ((show upper r6 < lower r5 * (1105/1000) by decide +kernel).trans_le ht)

/-- Restore feasibility by permitting a different November denominator.
    No claim is made that Phillip actually made this unreported revision. -/
def beforeMay : ℚ := 345000
def afterMay := beforeMay * (111/100)
def afterAugust := afterMay * (111/100)
def nineBase := r6.actual * 100 / r6.pct
theorem restored :
    centerFits r4 beforeMay ∧ centerFits r5 afterMay ∧ centerFits r6 nineBase ∧
    nineBase < afterAugust := by unfold centerFits; decide +kernel

/-- Target levels and comparable USD units; no transfer of the in-house policy. -/
theorem comparative_targets :
    may.day = p14.day ∧ p14.target = may.target * (114/100) ∧
    p16.target = nov.target * (1125/1000) ∧ nov.day < p16.day := by decide +kernel

theorem dbs_lower_tp_more_upside :
    nov.target < may.target ∧
    may.target/DBSMayPB.src_quote - 1 < nov.target/NVDAInvestment.src_price - 1 ∧
    Clears DBSMayPB.src_quote may.target 10 0 ∧ Clears NVDAInvestment.src_price nov.target 10 0 := by
  unfold Clears
  decide +kernel

/-- Only a conditional comparison if fiscal definitions and cumulative
    revenue coincide. Bounds allow both 24% readings and a rounded 11% raise. -/
theorem may_sales_if_aligned (f k : ℚ) (hf : within r4 f) (hk : 0 ≤ k ∧ k ≤ 1115/1000) :
    f*k < DBSMayPB.src_salesPlan - 1/2 := by
  have hi := mul_le_mul hf.2 hk.2 hk.1 (by decide +kernel : 0 ≤ upper r4)
  exact hi.trans_lt (by decide +kernel)

theorem november_sales_if_aligned (f : ℚ) (hf : within r6 f) :
    f < NVDAInvestment.src_revenue27 - 1/2 := by
  exact hf.2.trans_lt (by decide +kernel)

def remaining := NVDAInvestment.src_revenue27 - r6.actual
theorem q4_consistency : remaining = 130472 ∧
    130000*(1-3/100) ≤ remaining ∧ remaining ≤ 130000*(1+3/100) := by decide +kernel

/-- The 300 to 225 move would follow from WACC alone in this restricted
    terminal component if and only if the common growth rate is 3.6%. -/
theorem wacc_only (g : ℚ) (hg : g < 84/10) :
    terminalRatio 1 (84/10-g) (10-g) = 225/300 ↔ g = 36/10 := by
  unfold terminalRatio
  rw [div_eq_iff (by linarith : 10-g ≠ 0)]
  constructor <;> intro h <;> linarith

theorem wacc_ambiguity :
    terminalRatio 1 (84/10-3) (10-3) > 225/300 ∧
    terminalRatio 1 (84/10-42/10) (10-42/10) < 225/300 := by decide +kernel

theorem june_margin_and_price :
    (1+PhillipRamp.src_profitDelta/100) < (1+PhillipRamp.src_salesDelta/100) ∧
    p10.target > p9.target ∧ p10.rating = p9.rating ∧
    PhillipInventory.src_wacc < PhillipRamp.src_wacc := by decide +kernel

/-- A distinct repair changes only the precision allowed for the 9M rate:
    0.51pp instead of 0.50pp. This is a sensitivity test, not an issuer convention. -/
theorem precision_sensitive :
    let m : ℚ := 382447
    let k : ℚ := 110501/100000
    centerFits r4 (m / (111/100)) ∧ centerFits r5 m ∧
    1105/1000 < k ∧ k < 1115/1000 ∧
    70 - 51/100 ≤ 100*r6.actual/(m*k) ∧ 100*r6.actual/(m*k) < 70 - 1/2 := by
  unfold centerFits
  decide +kernel

theorem same_day_price_region (q : ℚ) (hq : 0 < q) :
    (10 < (p14.target/q - 1)*100 ∧ ¬ (10 < (may.target/q - 1)*100)) ↔
      2500/11 ≤ q ∧ q < 2850/11 := by
  have test (p : ℚ) : 10 < (p/q - 1)*100 ↔ 11*q < 10*p := by
    have a : 10 < (p/q - 1)*100 ↔ (11:ℚ)/10 < p/q := by
      constructor <;> intro ht <;> linarith
    rw [a,lt_div_iff₀ hq]
    constructor <;> intro ht <;> linarith
  rw [test,test,not_lt]
  simp only [may,p14]
  constructor <;> rintro ⟨x,y⟩ <;> constructor <;> linarith

theorem wacc_change_offsets_profit :
    terminalRatio (97/100) (79/10-4) (75/10-4) > 1 ∧
    terminalRatio (97/100) (79/10-4) (75/10-4) < p10.target/p9.target := by
  decide +kernel

theorem adjacent_wacc_changes :
    (79:ℚ)/10 - 68/10 = 11/10 ∧ 75/10 - 79/10 = (-4/10:ℚ) ∧
    10 - 84/10 = (16/10:ℚ) := by decide +kernel

end ReportModels.Joint
