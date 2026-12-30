module
public import ResearchCore.Thesis
public import ReportModels.DBSMayPB
@[expose] public section
set_option autoImplicit false
set_option maxHeartbeats 1200000
namespace ReportModels.Thesis.MayBook
open ResearchCore.Thesis ReportModels.DBSMayPB
-- Parent reading 9b3161e74b5841498a13ad72b17852b1d8b8ff6654446b96c1288f44dd9903a1
-- x1 = funding, x2 = capacity, x3 = price, x4 = ramp, x5 = other, x6 = multiple
def make (p : Point) : Case :=
  let inc := src_salesBase * src_growth / 100
  let rate := src_margin / 100
  let shares := src_marketCap * 1000 / src_quote
  let ops : Ops := ⟨src_salesBase, src_salesBase*rate, inc, inc*p.x2, p.x1, 1,
    p.x3, 1-rate, p.x4, 0, 0, 0⟩
  ⟨ops, 0, 0, .book (src_quote/src_openingPB) src_dps p.x5 shares p.x6,
   src_quote*(1+src_large/100)-src_dps⟩
def refPoint : Point := ⟨(1 : ℚ), (1 : ℚ), (1 : ℚ), (0 : ℚ), (0 : ℚ), src_peg⟩
def baseline := make refPoint
def scenarios : List Point := grid [(1 : ℚ), (17 / 20 : ℚ), (3 / 5 : ℚ), (2 / 5 : ℚ)] [(1 : ℚ), (9 / 10 : ℚ), (3 / 4 : ℚ)] [(1 : ℚ), (19 / 20 : ℚ), (17 / 20 : ℚ)] [(0 : ℚ), (10000 : ℚ), (20000 : ℚ)] [(0 : ℚ), (-1 : ℚ), (-3 : ℚ)] [(20 : ℚ), (18 : ℚ), (16 : ℚ)]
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
    assess (make p) (some src_quote) (some src_dps) (some ⟨src_large,none⟩) = some true ↔ boundary (make p) := by
  rw [buy_rating_iff _ _ _ _ hv (by norm_num [src_quote]), ← decision_iff]
  change _ ↔ src_quote*(1+src_large/100)-src_dps < target (make p)
  rw [sub_lt_iff_lt_add]
theorem baseValid : valid baseline = true ∧ preserves refPoint = true := by decide +kernel
def sliceCase (z : ℚ) := make {refPoint with x5 := z}
def critical : ℚ := (-423949210808399 / 154936250000000 : ℚ)
theorem sliceEquation (z : ℚ) :
    target (sliceCase z) - (sliceCase z).hurdle = (20 : ℚ) * (z - critical) := by
  norm_num [sliceCase,make,refPoint,target,value,net,cash,cashFor,fcf,cfo,discountedValue,
    taxChange,pretaxChange,grossChange,costChange,sales,delivered,critical,src_dps,src_growth,src_large,src_margin,src_marketCap,src_openingPB,src_peg,src_quote,src_salesBase]; ring
theorem thresholdIff (z : ℚ) : (sliceCase z).hurdle < target (sliceCase z) ↔ z > critical := by
  rw [← sub_pos, sliceEquation]
  constructor <;> intro h <;> linarith
theorem exactBoundary : beats (sliceCase critical) = false := by
  simp [beats, thresholdIff]
theorem guardedThreshold (z : ℚ) : checked (sliceCase z) = some true ↔
    valid (sliceCase z) = true ∧ z > critical := by
  rw [guarded_iff, ← decision_iff, thresholdIff]
def reportBarrier (_p : Point) : ℚ := src_target
def meetsReport (p : Point) := decide (reportBarrier p ≤ target (make p))
theorem reportIff (p : Point) (hs : 0 < slope (make p)) :
    meetsReport p = true ↔
    (reportBarrier p - base (make p))/slope (make p) ≤ delivered (make p).ops := by
  simp only [meetsReport,decide_eq_true_eq]
  rw [target_affine,div_le_iff₀ hs,mul_comm (slope (make p))]
  constructor <;> intro h <;> linarith
def reportWitness : Point := ⟨(1 : ℚ), (1 : ℚ), (1 : ℚ), (0 : ℚ), (0 : ℚ), (16 : ℚ)⟩
theorem reportComparisonReverses : valid (make reportWitness) = true ∧
    preserves reportWitness = true ∧ meetsReport reportWitness ≠ meetsReport refPoint := by decide +kernel
def nearestPoint : Point := ⟨(1 : ℚ), (1 : ℚ), (1 : ℚ), (0 : ℚ), (0 : ℚ), (16 : ℚ)⟩
theorem nearestReverses : flip baseline (make nearestPoint) = true ∧
    preserves nearestPoint = true ∧ changed refPoint nearestPoint = 1 := by decide +kernel
def jointPoint : Point := ⟨(3 / 5 : ℚ), (1 : ℚ), (1 : ℚ), (0 : ℚ), (0 : ℚ), (18 : ℚ)⟩
theorem jointReverses : flip baseline (make jointPoint) = true ∧
    preserves jointPoint = true ∧ changed refPoint jointPoint = 2 := by decide +kernel
def matchedPoint : Point := ⟨(1 : ℚ), (1 : ℚ), (1 : ℚ), (0 : ℚ), (0 : ℚ), (16 : ℚ)⟩
theorem matchedReverses : flip baseline (make matchedPoint) = true ∧
    preserves matchedPoint = true ∧ changed refPoint matchedPoint = 1 := by decide +kernel
theorem sameSalesAndProfit : sales (make matchedPoint).ops = sales baseline.ops ∧
    net (make matchedPoint).ops = net baseline.ops := by decide +kernel
theorem ratingFlipIff (spot div l : ℚ) (hp : 0 < spot) :
    changesFloor baseline (make matchedPoint) spot div l ↔
    min (target baseline) (target (make matchedPoint)) ≤ spot*(1+l/100)-div ∧
    spot*(1+l/100)-div < max (target baseline) (target (make matchedPoint)) :=
  changes_floor_iff _ _ _ _ _ baseValid.1 (by decide +kernel) hp
def separateShocks : List Point := [⟨(1 : ℚ), (1 : ℚ), (1 : ℚ), (0 : ℚ), (0 : ℚ), (18 : ℚ)⟩, ⟨(3 / 5 : ℚ), (1 : ℚ), (1 : ℚ), (0 : ℚ), (0 : ℚ), src_peg⟩]
theorem properSubsetsDoNotReverse : separateShocks.all (fun p =>
    valid (make p) && preserves p && (beats (make p) == beats baseline)) = true := by decide +kernel
end ReportModels.Thesis.MayBook
