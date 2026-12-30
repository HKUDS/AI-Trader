module
public import ResearchCore.Thesis
public import ReportModels.NVDAInvestment
@[expose] public section
set_option autoImplicit false
set_option maxHeartbeats 1200000
namespace ReportModels.Thesis.NovemberPE
open ResearchCore.Thesis ReportModels.NVDAInvestment
-- Parent reading aca5072fb7377e1f40e1838e9f125078d7accf753fee90f8b983b150b6ef1452
-- x1 = funding, x2 = deployment, x3 = price, x4 = ramp, x5 = multiple, x6 = dilution
def make (p : Point) : Case :=
  let cap := src_revenue28 - src_revenue27
  let inc := src_revenue27 * src_managementGrowth / 100
  let cost := 1 - (src_profit28 - src_profit27) / cap
  let shares := src_marketCap * 1000 / src_price * p.x6
  let ops : Ops := ⟨src_revenue27, src_profit27, inc, cap, p.x1, p.x2, p.x3,
    cost, p.x4, 0, 0, 0⟩
  ⟨ops, src_profit28-src_fcf28-src_capex28, src_capex28,
   .earnings src_profit27 (1/12) shares p.x5, src_price*(1+src_largeThreshold/100)⟩
def refPoint : Point := ⟨(1 : ℚ), (1 : ℚ), (1 : ℚ), (0 : ℚ), src_multiple, (1 : ℚ)⟩
def baseline := make refPoint
def scenarios : List Point := grid [(1 : ℚ), (17 / 20 : ℚ), (13 / 20 : ℚ), (2 / 5 : ℚ)] [(1 : ℚ), (9 / 10 : ℚ), (7 / 10 : ℚ)] [(1 : ℚ), (19 / 20 : ℚ), (17 / 20 : ℚ)] [(0 : ℚ), (15000 : ℚ), (40000 : ℚ)] [(13 : ℚ), (11 : ℚ), (9 : ℚ)] [(1 : ℚ), (11 / 10 : ℚ), (5 / 4 : ℚ)]
def preserves (p : Point) := premise false false (make p)
def reversals := constrained make refPoint false false scenarios
theorem searchSpecification (p : Point) :
    p ∈ reversals ↔ p ∈ scenarios ∧ valid baseline = true ∧ valid (make p) = true ∧
    ¬ (boundary baseline ↔ boundary (make p)) ∧ preserves p = true :=
  constrained_exact make refPoint p false false scenarios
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
theorem sourceBuyIff (p : Point) (hv : valid (make p) = true) :
    assess (make p) (some src_price) (some 0) (some ⟨src_largeThreshold,none⟩) = some true ↔ boundary (make p) := by
  rw [buy_rating_iff _ _ _ _ hv (by norm_num [src_price]), ← decision_iff]
  simp [make]

theorem baseValid : valid baseline = true ∧ preserves refPoint = true := by decide +kernel
def sliceCase (z : ℚ) := make {refPoint with x1 := z}
def critical : ℚ := (3552060 / 23434411 : ℚ)
theorem sliceEquation (z : ℚ) :
    target (sliceCase z) - (sliceCase z).hurdle = (294172161283 / 3637404000 : ℚ) * (z - critical) := by
  norm_num [sliceCase,make,refPoint,target,value,net,cash,cashFor,fcf,cfo,discountedValue,
    taxChange,pretaxChange,grossChange,costChange,sales,delivered,critical,src_capex28,src_fcf28,src_largeThreshold,src_managementGrowth,src_marketCap,src_multiple,src_price,src_profit27,src_profit28,src_revenue27,src_revenue28]; ring
theorem thresholdIff (z : ℚ) : (sliceCase z).hurdle < target (sliceCase z) ↔ z > critical := by
  rw [← sub_pos, sliceEquation]
  constructor <;> intro h <;> linarith
theorem exactBoundary : beats (sliceCase critical) = false := by
  simp [beats, thresholdIff]
theorem guardedThreshold (z : ℚ) : checked (sliceCase z) = some true ↔
    valid (sliceCase z) = true ∧ z > critical := by
  rw [guarded_iff, ← decision_iff, thresholdIff]
def reportBarrier (_p : Point) : ℚ := src_reportedTarget
def meetsReport (p : Point) := decide (reportBarrier p ≤ target (make p))
theorem reportIff (p : Point) (hs : 0 < slope (make p)) :
    meetsReport p = true ↔
    (reportBarrier p - base (make p))/slope (make p) ≤ delivered (make p).ops := by
  simp only [meetsReport,decide_eq_true_eq]
  rw [target_affine,div_le_iff₀ hs,mul_comm (slope (make p))]
  constructor <;> intro h <;> linarith
def reportWitness : Point := ⟨(1 : ℚ), (1 : ℚ), (1 : ℚ), (0 : ℚ), src_multiple, (11 / 10 : ℚ)⟩
theorem reportComparisonReverses : valid (make reportWitness) = true ∧
    preserves reportWitness = true ∧ meetsReport reportWitness ≠ meetsReport refPoint := by decide +kernel
def nearestPoint : Point := ⟨(1 : ℚ), (1 : ℚ), (1 : ℚ), (0 : ℚ), (9 : ℚ), (11 / 10 : ℚ)⟩
theorem nearestReverses : flip baseline (make nearestPoint) = true ∧
    preserves nearestPoint = true ∧ changed refPoint nearestPoint = 2 := by decide +kernel
def jointPoint : Point := ⟨(1 : ℚ), (1 : ℚ), (1 : ℚ), (0 : ℚ), (9 : ℚ), (11 / 10 : ℚ)⟩
theorem jointReverses : flip baseline (make jointPoint) = true ∧
    preserves jointPoint = true ∧ changed refPoint jointPoint = 2 := by decide +kernel
def matchedPoint : Point := ⟨(1 : ℚ), (1 : ℚ), (1 : ℚ), (0 : ℚ), (9 : ℚ), (11 / 10 : ℚ)⟩
theorem matchedReverses : flip baseline (make matchedPoint) = true ∧
    preserves matchedPoint = true ∧ changed refPoint matchedPoint = 2 := by decide +kernel
theorem sameSalesAndProfit : sales (make matchedPoint).ops = sales baseline.ops ∧
    net (make matchedPoint).ops = net baseline.ops := by decide +kernel
theorem ratingFlipIff (spot div l : ℚ) (hp : 0 < spot) :
    changesFloor baseline (make matchedPoint) spot div l ↔
    min (target baseline) (target (make matchedPoint)) ≤ spot*(1+l/100)-div ∧
    spot*(1+l/100)-div < max (target baseline) (target (make matchedPoint)) :=
  changes_floor_iff _ _ _ _ _ baseValid.1 (by decide +kernel) hp
def separateShocks : List Point := [⟨(1 : ℚ), (1 : ℚ), (1 : ℚ), (0 : ℚ), src_multiple, (11 / 10 : ℚ)⟩, ⟨(1 : ℚ), (1 : ℚ), (1 : ℚ), (0 : ℚ), (9 : ℚ), (1 : ℚ)⟩]
theorem properSubsetsDoNotReverse : separateShocks.all (fun p =>
    valid (make p) && preserves p && (beats (make p) == beats baseline)) = true := by decide +kernel
end ReportModels.Thesis.NovemberPE
