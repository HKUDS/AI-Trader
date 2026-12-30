module
public import ResearchCore.Thesis
public import ReportModels.PhillipInventory
@[expose] public section
set_option autoImplicit false
set_option maxHeartbeats 1200000
namespace ReportModels.Thesis.Inventory
open ResearchCore.Thesis ReportModels.PhillipInventory
-- Parent reading 7b5d048b711b9bcf09da1b26d84b784bba5c318b3e73717a9cfcda46ac681cbb
-- x1 = tax, x2 = working, x3 = capex, x4 = g, x5 = tail, x6 = ramp
def make (p : Point) : Case :=
  let inc := 200 * src_salesDelta / 100
  let ops : Ops := ⟨200, 100, inc, inc, 1, 1, 1, 1/2, p.x6, 0, src_charge, p.x1⟩
  let prior := discountedValue (ops.net0-10) (src_oldWacc/100) p.x4 1 1 0 0 1
  ⟨ops, p.x2, p.x3, .discounted (src_wacc/100) p.x4 1 p.x5 (src_charge*p.x1) 0 1,
   prior * 1⟩
def refPoint : Point := ⟨(1 / 5 : ℚ), (0 : ℚ), (10 : ℚ), (1 / 25 : ℚ), (1 : ℚ), (0 : ℚ)⟩
def baseline := make refPoint
def scenarios : List Point := grid [(1 / 5 : ℚ), (0 : ℚ), (3 / 10 : ℚ)] [(0 : ℚ), (5 : ℚ), (15 : ℚ)] [(10 : ℚ), (12 : ℚ), (15 : ℚ)] [(1 / 25 : ℚ), (1 / 50 : ℚ), (0 : ℚ)] [(1 : ℚ), (19 / 20 : ℚ), (9 / 10 : ℚ), (4 / 5 : ℚ), (21 / 20 : ℚ)] [(0 : ℚ), (1 : ℚ), (3 : ℚ)]
def preserves (p : Point) := premise true true (make p)
def reversals := constrained make refPoint true true scenarios
theorem searchSpecification (p : Point) :
    p ∈ reversals ↔ p ∈ scenarios ∧ valid baseline = true ∧ valid (make p) = true ∧
    ¬ (boundary baseline ↔ boundary (make p)) ∧ preserves p = true :=
  constrained_exact make refPoint p true true scenarios
theorem conditions (p : Point) : checked (make p) = some true ↔
    valid (make p) = true ∧ boundary (make p) := guarded_iff _
theorem profitTest (p : Point) (h : (make p).ops.tax < 1) :
    let o := (make p).ops
    o.net0 < net o ↔ o.ramp+o.charge < delivered o*(o.price-o.unitCost)+o.saving :=
  earnings_gain_iff _ h
theorem deliveryTest (p : Point) (hs : 0 < slope (make p))
    (hq : 0 ≤ (make p).ops.funding * (make p).ops.deployment) :
    let a := make p
    a.hurdle < target a ↔
    required a < a.ops.demand * (a.ops.funding*a.ops.deployment) ∧
    required a < a.ops.capacity * (a.ops.funding*a.ops.deployment) :=
  bottlenecks_iff _ hs hq
theorem noPublishedPolicy (p : Point) (spot div : Option ℚ) :
    assess (make p) spot div none = none := no_policy _ _ _
theorem conditionalBandIff (p : Point) (spot div lower upper : ℚ)
    (hv : valid (make p) = true) (hp : 0 < spot) :
    assess (make p) (some spot) (some div) (some ⟨lower,some upper⟩) = some true ↔
    spot*(1+lower/100) < target (make p)+div ∧ target (make p)+div ≤ spot*(1+upper/100) :=
  interval_rating_iff _ _ _ _ _ hv hp
theorem noncashBridge (p : Point) (z : ℚ) :
    let a := make p
    let o := {a.ops with charge := a.ops.charge+z}
    fcf (cashFor o a.working a.capex) (net o) = fcf (cash a) (net a.ops)+z*a.ops.tax :=
  noncash_effect _ _ _ _
theorem chargeNotTwice :
    fcf (cash baseline) (net baseline.ops) -
    fcf ⟨0,baseline.working,baseline.capex⟩ (net baseline.ops) = src_charge :=
  no_cash_double_count baseline.ops _ _
theorem baseValid : valid baseline = true ∧ preserves refPoint = true := by decide +kernel
def sliceCase (z : ℚ) := make {refPoint with x2 := z}
def critical : ℚ := (258819 / 27950 : ℚ)
theorem sliceEquation (z : ℚ) :
    target (sliceCase z) - (sliceCase z).hurdle = (-200 / 7 : ℚ) * (z - critical) := by
  norm_num [sliceCase,make,refPoint,target,value,net,cash,cashFor,fcf,cfo,discountedValue,
    taxChange,pretaxChange,grossChange,costChange,sales,delivered,critical,src_charge,src_oldWacc,src_salesDelta,src_wacc]; ring
theorem thresholdIff (z : ℚ) : (sliceCase z).hurdle < target (sliceCase z) ↔ z < critical := by
  rw [← sub_pos, sliceEquation]
  constructor <;> intro h <;> linarith
theorem exactBoundary : beats (sliceCase critical) = false := by
  simp [beats, thresholdIff]
theorem guardedThreshold (z : ℚ) : checked (sliceCase z) = some true ↔
    valid (sliceCase z) = true ∧ z < critical := by
  rw [guarded_iff, ← decision_iff, thresholdIff]
def reportBarrier (p : Point) : ℚ := discountedValue ((make p).ops.net0-10) (src_oldWacc/100) p.x4 1 1 0 0 1 * src_target / src_oldTarget
def meetsReport (p : Point) := decide (reportBarrier p ≤ target (make p))
theorem reportIff (p : Point) (hs : 0 < slope (make p)) :
    meetsReport p = true ↔
    (reportBarrier p - base (make p))/slope (make p) ≤ delivered (make p).ops := by
  simp only [meetsReport,decide_eq_true_eq]
  rw [target_affine,div_le_iff₀ hs,mul_comm (slope (make p))]
  constructor <;> intro h <;> linarith
def reportWitness : Point := ⟨(1 / 5 : ℚ), (0 : ℚ), (10 : ℚ), (1 / 25 : ℚ), (21 / 20 : ℚ), (0 : ℚ)⟩
theorem reportComparisonReverses : valid (make reportWitness) = true ∧
    preserves reportWitness = true ∧ meetsReport reportWitness ≠ meetsReport refPoint := by decide +kernel
def nearestPoint : Point := ⟨(1 / 5 : ℚ), (15 : ℚ), (10 : ℚ), (1 / 25 : ℚ), (1 : ℚ), (0 : ℚ)⟩
theorem nearestReverses : flip baseline (make nearestPoint) = true ∧
    preserves nearestPoint = true ∧ changed refPoint nearestPoint = 1 := by decide +kernel
def jointPoint : Point := ⟨(1 / 5 : ℚ), (0 : ℚ), (10 : ℚ), (1 / 25 : ℚ), (9 / 10 : ℚ), (1 : ℚ)⟩
theorem jointReverses : flip baseline (make jointPoint) = true ∧
    preserves jointPoint = true ∧ changed refPoint jointPoint = 2 := by decide +kernel
def matchedPoint : Point := ⟨(1 / 5 : ℚ), (15 : ℚ), (10 : ℚ), (1 / 25 : ℚ), (1 : ℚ), (0 : ℚ)⟩
theorem matchedReverses : flip baseline (make matchedPoint) = true ∧
    preserves matchedPoint = true ∧ changed refPoint matchedPoint = 1 := by decide +kernel
theorem sameSalesAndProfit : sales (make matchedPoint).ops = sales baseline.ops ∧
    net (make matchedPoint).ops = net baseline.ops := by decide +kernel
theorem ratingFlipIff (spot div l u : ℚ) (hp : 0 < spot) :
    changesBand baseline (make matchedPoint) spot div l u ↔
    (priceIn (target baseline) spot div l u ∧ ¬priceIn (target (make matchedPoint)) spot div l u) ∨
    (priceIn (target (make matchedPoint)) spot div l u ∧ ¬priceIn (target baseline) spot div l u) :=
  changes_band_iff _ _ _ _ _ _ baseValid.1 (by decide +kernel) hp
def separateShocks : List Point := [⟨(1 / 5 : ℚ), (0 : ℚ), (10 : ℚ), (1 / 25 : ℚ), (1 : ℚ), (1 : ℚ)⟩, ⟨(1 / 5 : ℚ), (0 : ℚ), (10 : ℚ), (1 / 25 : ℚ), (9 / 10 : ℚ), (0 : ℚ)⟩]
theorem properSubsetsDoNotReverse : separateShocks.all (fun p =>
    valid (make p) && preserves p && (beats (make p) == beats baseline)) = true := by decide +kernel
end ReportModels.Thesis.Inventory
