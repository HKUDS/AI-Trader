module
public import ResearchCore.ReportRoutes
public import ReportModels.ThesisBatch
public import ReportModels.SourceAuditBatch

@[expose] public section
set_option autoImplicit false
set_option maxHeartbeats 2000000
namespace ReportModels.OtherReports
open ResearchCore.Thesis ResearchCore.SourceAudit ResearchCore.ReportRoutes
open ReportModels

/-- Policy thresholds are evaluated only for a matching broker. -/
theorem missing_phillip (p t d : ℚ) (small : Bool) :
    classify .guidanceFY24 p t d small = none ∧
    classify .blackwellFY26 p t d small = none ∧
    classify .inventoryFY26 p t d small = none ∧
    classify .rollFY27 p t d small = none := by
  exact ⟨rfl,rfl,rfl,rfl⟩

inductive Repair where
  | printed | salesMargin | growthMargin

def mayProfit : Repair → ℚ
  | .printed => DBSMayPB.src_netPlan
  | .salesMargin => DBSMayPB.src_salesPlan * DBSMayPB.src_margin/100
  | .growthMargin => DBSMayPB.src_salesBase*(1+DBSMayPB.src_growth/100)*DBSMayPB.src_margin/100

def mayBook (r : Repair) (other : ℚ) : Input .mayFYApr27 .book .scenario :=
  ⟨DBSMayPB.src_quote/DBSMayPB.src_openingPB +
    mayProfit r / (DBSMayPB.src_marketCap*1000/DBSMayPB.src_quote) - DBSMayPB.src_dps + other,
    "FY Apr, constant spot share proxy; dividend per fiscal year"⟩

def mayPrice (r : Repair) (other : ℚ) :=
  bookPrice (mayBook r other) ⟨DBSMayPB.src_peg,"FY27F P/BV"⟩

def mayRate (small : Bool) := if small then DBSMayPB.src_small else DBSMayPB.src_large
def mayDividend (matched : Bool) := if matched then DBSMayPB.src_dps else 0
def equityCut (r : Repair) (matched small : Bool) :=
  (DBSMayPB.src_quote*(1+mayRate small/100)-mayDividend matched)/20 - (mayBook r 0).value

theorem may_equity_iff (r : Repair) (matched small : Bool) (other : ℚ) :
    Clears DBSMayPB.src_quote (mayPrice r other) (mayRate small) (mayDividend matched) ↔
    equityCut r matched small < other := by
  unfold Clears mayPrice equityCut bookPrice mayBook DBSMayPB.src_peg
  dsimp
  constructor <;> intro h <;> linarith

theorem may_matches_operations :
    mayPrice .growthMargin 0 = target Thesis.MayBook.baseline := by decide +kernel

theorem may_growth_misses :
    sales Thesis.MayBook.baseline.ops < DBSMayPB.src_salesPlan ∧
    net Thesis.MayBook.baseline.ops < DBSMayPB.src_netPlan := by decide +kernel

theorem may_robust (r : Repair) (matched small : Bool) :
    equityCut r matched small < 0 ∧
    equityCut r matched small ≤ equityCut .growthMargin false small := by
  cases r <;> cases matched <;> cases small <;> decide +kernel

theorem may_all_iff (other : ℚ) (small : Bool) :
    (∀ r paid, Clears DBSMayPB.src_quote (mayPrice r other) (mayRate small) (mayDividend paid))
      ↔ equityCut .growthMargin false small < other := by
  constructor
  · intro h
    exact (may_equity_iff _ _ _ _).mp (h .growthMargin false)
  · intro h r p
    exact (may_equity_iff _ _ _ _).mpr ((may_robust r p small).2.trans_lt h)

def forwardProxy := DBSMayPB.src_quote / DBSMayPB.src_forwardPB * DBSMayPB.src_peg

theorem may_forward_reading :
    forwardProxy = 2439/10 ∧ forwardProxy ≠ DBSMayPB.src_target ∧
    Clears DBSMayPB.src_quote forwardProxy DBSMayPB.src_large 0 ∧
    ¬ Clears DBSMayPB.src_quote forwardProxy DBSMayPB.src_small DBSMayPB.src_dps := by
  unfold Clears
  decide +kernel

theorem may_forward_rounding (q m : ℚ)
    (hq : inside DBSMayPB.src_quote (1/200) q)
    (hm : inside DBSMayPB.src_forwardPB (1/20) m) :
    q*(1+10/100) < 20*(q/m) ∧ 20*(q/m)+7/10 < q*(1+15/100) ∧
      20*(q/m) < 250-1/2 := by
  simp only [inside,DBSMayPB.src_quote,DBSMayPB.src_forwardPB] at hq hm
  have h : 0 < m := by linarith
  have h1 : 0 < q := by linarith
  have lo : 11*q/200 < q/m := by
    rw [lt_div_iff₀ h]
    nlinarith [mul_le_mul_of_nonneg_left hm.2 h1.le]
  have hi : q/m < 56*q/1000 := by
    rw [div_lt_iff₀ h]
    nlinarith [mul_le_mul_of_nonneg_left hm.1 h1.le]
  refine ⟨by linarith,by linarith,?_⟩
  have h2 : q/m < 2495/200 := by rw [div_lt_iff₀ h]; linarith
  linarith

theorem guidance_margin :
    impliedMargin (r := .guidanceFY24) ⟨PhillipGuidance.src_salesDelta,"sales"⟩
      ⟨PhillipGuidance.src_profitDelta,"PATMI"⟩ = some (76/65) := by decide +kernel

theorem guidance_savings (saving : ℚ) :
    30*(1+PhillipGuidance.src_profitDelta/100) ≤
      net {Thesis.Guidance.baseline.ops with saving := saving} ↔ 3 ≤ saving := by
  norm_num [net,pretaxChange,taxChange,grossChange,costChange,sales,delivered,
    Thesis.Guidance.baseline,Thesis.Guidance.make,Thesis.Guidance.refPoint,
    PhillipGuidance.src_salesDelta,PhillipGuidance.src_profitDelta]
  constructor <;> intro h <;> linarith

theorem blackwell_margin :
    impliedMargin (r := .blackwellFY26) ⟨PhillipRamp.src_salesDelta,"sales"⟩
      ⟨PhillipRamp.src_profitDelta,"PATMI"⟩ = some (97/105) := by decide +kernel

theorem blackwell_ramp (ramp : ℚ) :
    net {Thesis.Blackwell.baseline.ops with ramp := ramp} ≤
      40*(1+PhillipRamp.src_profitDelta/100) ↔ 4 ≤ ramp := by
  norm_num [net,pretaxChange,taxChange,grossChange,costChange,sales,delivered,
    Thesis.Blackwell.baseline,Thesis.Blackwell.make,Thesis.Blackwell.refPoint,
    PhillipRamp.src_salesDelta,PhillipRamp.src_profitDelta]
  constructor <;> intro h <;> linarith

theorem blackwell_terminal (g x : ℚ) (hg : g < PhillipRamp.src_oldWacc) (hx : x ≤ 1) :
    terminalRatio x (PhillipRamp.src_oldWacc-g) (PhillipRamp.src_wacc-g) < 1 :=
  rising_wacc _ _ _ _ (by decide +kernel) hg hx

/-- The charge is a level, the stated PATMI cut is approximate. -/
def approximateCut : Input .inventoryFY26 .profitChange .approximate :=
  ⟨PhillipInventory.src_profitDelta,"approximate cut, not used in an equality"⟩

theorem inventory_charge (t : ℚ) :
    let o := {Thesis.Inventory.baseline.ops with tax := t}
    net o = 100 - PhillipInventory.src_charge*(1-t) ∧
      fcf (cashFor o 0 10) (net o) = 90 + PhillipInventory.src_charge*t := by
  norm_num [fcf,cfo,cashFor,net,pretaxChange,taxChange,grossChange,costChange,sales,delivered,
    Thesis.Inventory.baseline,Thesis.Inventory.make,Thesis.Inventory.refPoint,
    PhillipInventory.src_charge,PhillipInventory.src_salesDelta]
  constructor <;> ring

theorem inventory_prior (tax cutPct prior : ℚ) (h : 0 < cutPct) :
    prior*cutPct/100 = PhillipInventory.src_charge*(1-tax) ↔
      prior = 100 * PhillipInventory.src_charge*(1-tax)/cutPct := by
  rw [eq_div_iff h.ne']
  constructor <;> intro hh <;> linarith

theorem inventory_terminal (g : ℚ) (hg : g < PhillipInventory.src_wacc) :
    1 < terminalRatio 1 (PhillipInventory.src_oldWacc-g) (PhillipInventory.src_wacc-g) := by
  unfold terminalRatio
  rw [lt_div_iff₀ (sub_pos.mpr hg)]
  linarith [show PhillipInventory.src_wacc < PhillipInventory.src_oldWacc by decide +kernel]

theorem roll_margin :
    impliedMargin (r := .rollFY27) ⟨PhillipRoll.src_salesDelta,"sales"⟩
      ⟨PhillipRoll.src_profitDelta,"PATMI"⟩ = some (13/14) := by decide +kernel

def rollRatio (cash : ℚ) :=
  terminalRatio cash (PhillipRoll.src_wacc-PhillipRoll.src_oldGrowth)
    (PhillipRoll.src_wacc-PhillipRoll.src_growth)

theorem roll_required (cash : ℚ) :
    1 < rollRatio cash ↔ 11/10 < cash := by
  have formula := cash_needed cash (PhillipRoll.src_wacc-PhillipRoll.src_oldGrowth)
    (PhillipRoll.src_wacc-PhillipRoll.src_growth) 1 (by decide +kernel) (by decide +kernel)
  unfold rollRatio
  rw [formula, show 1*(PhillipRoll.src_wacc-PhillipRoll.src_growth) /
    (PhillipRoll.src_wacc-PhillipRoll.src_oldGrowth) = 11/10 by decide +kernel]

theorem roll_comparison :
    rollRatio (1+PhillipRoll.src_profitDelta/100) = 52/55 ∧
    rollRatio (121/100) = PhillipRoll.src_target/PhillipRoll.src_oldTarget := by decide +kernel

end ReportModels.OtherReports
