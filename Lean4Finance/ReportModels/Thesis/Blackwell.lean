module
public import ResearchCore.Thesis
public import ReportModels.PhillipRamp
@[expose] public section
set_option autoImplicit false
set_option maxHeartbeats 1200000
namespace ReportModels.Thesis.Blackwell
open ResearchCore.Thesis ReportModels.PhillipRamp
-- Parent reading 416ad87f4f75189e56b5ccda70740bb94c454d58ca36c5f630f7a317ef791c7c
-- x1 = deployment, x2 = price, x3 = ramp, x4 = working, x5 = g, x6 = tail
def make (p : Point) : Case :=
  let inc := 100 * src_salesDelta / 100
  let ops : Ops := ⟨100, 40, inc, inc, 1, p.x1, p.x2, 1/2, p.x3, 0, 0, 1/5⟩
  let prior := discountedValue (ops.net0-10) (src_oldWacc/100) p.x5 1 1 0 0 1
  ⟨ops, p.x4, 10, .discounted (src_wacc/100) p.x5 1 p.x6 (0) 0 1,
   prior * 1⟩
def refPoint : Point := ⟨(1 : ℚ), (1 : ℚ), (4 : ℚ), (0 : ℚ), (1 / 25 : ℚ), (1 : ℚ)⟩
def baseline := make refPoint
def scenarios : List Point := grid [(1 : ℚ), (3 / 4 : ℚ), (1 / 2 : ℚ)] [(1 : ℚ), (11 / 10 : ℚ), (9 / 10 : ℚ)] [(4 : ℚ), (2 : ℚ), (0 : ℚ)] [(0 : ℚ), (-3 : ℚ), (-6 : ℚ)] [(1 / 25 : ℚ), (1 / 50 : ℚ), (0 : ℚ)] [(1 : ℚ), (23 / 20 : ℚ), (3 / 2 : ℚ), (17 / 10 : ℚ)]
def preserves (p : Point) := premise true false (make p)
def reversals := constrained make refPoint true false scenarios
theorem searchSpecification (p : Point) :
    p ∈ reversals ↔ p ∈ scenarios ∧ valid baseline = true ∧ valid (make p) = true ∧
    ¬ (boundary baseline ↔ boundary (make p)) ∧ preserves p = true :=
  constrained_exact make refPoint p true false scenarios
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
theorem baseValid : valid baseline = true ∧ preserves refPoint = true := by decide +kernel
def sliceCase (z : ℚ) := make {refPoint with x6 := z}
def critical : ℚ := (26303 / 17920 : ℚ)
theorem sliceEquation (z : ℚ) :
    target (sliceCase z) - (sliceCase z).hurdle = (768000 / 1079 : ℚ) * (z - critical) := by
  norm_num [sliceCase,make,refPoint,target,value,net,cash,cashFor,fcf,cfo,discountedValue,
    taxChange,pretaxChange,grossChange,costChange,sales,delivered,critical,src_oldWacc,src_salesDelta,src_wacc]; ring
theorem thresholdIff (z : ℚ) : (sliceCase z).hurdle < target (sliceCase z) ↔ z > critical := by
  rw [← sub_pos, sliceEquation]
  constructor <;> intro h <;> linarith
theorem exactBoundary : beats (sliceCase critical) = false := by
  simp [beats, thresholdIff]
theorem guardedThreshold (z : ℚ) : checked (sliceCase z) = some true ↔
    valid (sliceCase z) = true ∧ z > critical := by
  rw [guarded_iff, ← decision_iff, thresholdIff]
def reportBarrier (p : Point) : ℚ := discountedValue ((make p).ops.net0-10) (src_oldWacc/100) p.x5 1 1 0 0 1 * src_target / src_oldTarget
def meetsReport (p : Point) := decide (reportBarrier p ≤ target (make p))
theorem reportIff (p : Point) (hs : 0 < slope (make p)) :
    meetsReport p = true ↔
    (reportBarrier p - base (make p))/slope (make p) ≤ delivered (make p).ops := by
  simp only [meetsReport,decide_eq_true_eq]
  rw [target_affine,div_le_iff₀ hs,mul_comm (slope (make p))]
  constructor <;> intro h <;> linarith
def reportWitness : Point := ⟨(1 : ℚ), (1 : ℚ), (4 : ℚ), (0 : ℚ), (1 / 25 : ℚ), (3 / 2 : ℚ)⟩
theorem reportComparisonReverses : valid (make reportWitness) = true ∧
    preserves reportWitness = true ∧ meetsReport reportWitness ≠ meetsReport refPoint := by decide +kernel
def nearestPoint : Point := ⟨(1 : ℚ), (1 : ℚ), (4 : ℚ), (0 : ℚ), (1 / 25 : ℚ), (3 / 2 : ℚ)⟩
theorem nearestReverses : flip baseline (make nearestPoint) = true ∧
    preserves nearestPoint = true ∧ changed refPoint nearestPoint = 1 := by decide +kernel
def jointPoint : Point := ⟨(1 : ℚ), (1 : ℚ), (4 : ℚ), (-3 : ℚ), (0 : ℚ), (23 / 20 : ℚ)⟩
theorem jointReverses : flip baseline (make jointPoint) = true ∧
    preserves jointPoint = true ∧ changed refPoint jointPoint = 3 := by decide +kernel
def matchedPoint : Point := ⟨(1 : ℚ), (1 : ℚ), (4 : ℚ), (0 : ℚ), (1 / 25 : ℚ), (3 / 2 : ℚ)⟩
theorem matchedReverses : flip baseline (make matchedPoint) = true ∧
    preserves matchedPoint = true ∧ changed refPoint matchedPoint = 1 := by decide +kernel
theorem sameSalesAndProfit : sales (make matchedPoint).ops = sales baseline.ops ∧
    net (make matchedPoint).ops = net baseline.ops := by decide +kernel
theorem ratingFlipIff (spot div l u : ℚ) (hp : 0 < spot) :
    changesBand baseline (make matchedPoint) spot div l u ↔
    (priceIn (target baseline) spot div l u ∧ ¬priceIn (target (make matchedPoint)) spot div l u) ∨
    (priceIn (target (make matchedPoint)) spot div l u ∧ ¬priceIn (target baseline) spot div l u) :=
  changes_band_iff _ _ _ _ _ _ baseValid.1 (by decide +kernel) hp
def separateShocks : List Point := [⟨(1 : ℚ), (1 : ℚ), (4 : ℚ), (0 : ℚ), (1 / 25 : ℚ), (23 / 20 : ℚ)⟩, ⟨(1 : ℚ), (1 : ℚ), (4 : ℚ), (0 : ℚ), (0 : ℚ), (1 : ℚ)⟩, ⟨(1 : ℚ), (1 : ℚ), (4 : ℚ), (0 : ℚ), (0 : ℚ), (23 / 20 : ℚ)⟩, ⟨(1 : ℚ), (1 : ℚ), (4 : ℚ), (-3 : ℚ), (1 / 25 : ℚ), (1 : ℚ)⟩, ⟨(1 : ℚ), (1 : ℚ), (4 : ℚ), (-3 : ℚ), (1 / 25 : ℚ), (23 / 20 : ℚ)⟩, ⟨(1 : ℚ), (1 : ℚ), (4 : ℚ), (-3 : ℚ), (0 : ℚ), (1 : ℚ)⟩]
theorem properSubsetsDoNotReverse : separateShocks.all (fun p =>
    valid (make p) && preserves p && (beats (make p) == beats baseline)) = true := by decide +kernel
end ReportModels.Thesis.Blackwell
