module
public import ReportModels.NovemberInterventions
public import ReportModels.NovemberAttribution
@[expose] public section
set_option autoImplicit false
set_option maxHeartbeats 2600000
namespace ReportModels.NovemberRobust
open ReportModels.NovemberTable ReportModels.NovemberAttribution
open ReportModels.NovemberGlobal
open ReportModels.NovemberMechanism (hurdle)
open ResearchCore.SourceAudit

inductive Denom where
  | fixed | refreshed | spot

def count (i j : Basis) : Denom → ℚ
  | .fixed => smooth.shares
  | .refreshed => (profit27 i * fyPE27 + 11 * profit28 i j * fyPE28) / (12 * market.quote)
  | .spot => 3031170 / market.quote

def distribution (paid : Bool) := if paid then market.quote * snapshotYield / 100 else 0
def amount (i j : Basis) (jan : ℚ) := profit28 i j - jan + profit27 i / 12
def revisedPrice (i j : Basis) (k : Denom) (jan : ℚ) :=
  13 * (amount i j jan / count i j k)

def needJanBelow (i j : Basis) (k : Denom) (paid small : Bool) :=
  profit28 i j + profit27 i / 12 - (hurdle small - distribution paid)*count i j k/13

def passes (i j : Basis) (k : Denom) (paid small : Bool) (jan : ℚ) :=
  hurdle small < revisedPrice i j k jan + distribution paid

theorem valid_repairs (i j : Basis) (k : Denom) :
    0 < count i j k ∧ count i j k < 24200 ∧ 232762 < profit27 i ∧
    396000 < profit28 i j ∧ profit28 i j < 399000 := by
  cases i <;> cases j <;> cases k <;> decide +kernel

/-- Algebraic solution covers all nonnegative monthly splits, including both endpoints. -/
theorem switch (i j : Basis) (k : Denom) (paid small : Bool) (jan : ℚ) :
    passes i j k paid small jan ↔ jan < needJanBelow i j k paid small := by
  have h := (valid_repairs i j k).1
  unfold passes revisedPrice
  rw [← sub_lt_iff_lt_add,← mul_div_assoc,lt_div_iff₀ h]
  unfold amount needJanBelow
  constructor <;> intro a <;> linarith

theorem limits (i j : Basis) (k : Denom) (paid small : Bool) :
    0 < needJanBelow i j k paid small ∧
    needJanBelow i j k paid small < profit28 i j ∧
    profit28 i j / 12 < needJanBelow i j k paid small := by
  cases i <;> cases j <;> cases k <;> cases paid <;> cases small <;> decide +kernel

theorem robust_uniform (i j : Basis) (k : Denom) (paid small : Bool) :
    passes i j k paid small (profit28 i j/12) :=
  (switch _ _ _ _ _ _).mpr (limits i j k paid small).2.2

theorem open_calendar (i j : Basis) (k : Denom) (paid small : Bool) :
    OpenQuestion (fun jan => 0 ≤ jan ∧ jan ≤ profit28 i j) (passes i j k paid small) := by
  obtain ⟨lo,hi,_⟩ := limits i j k paid small
  exact ⟨⟨0,⟨le_rfl,(lo.trans hi).le⟩,(switch _ _ _ _ _ _).mpr lo⟩,
         ⟨_,⟨lo.le,hi.le⟩,fun p => (lt_irrefl _) ((switch _ _ _ _ _ _).mp p)⟩⟩

theorem strict_edge (i j : Basis) (k : Denom) (paid small : Bool) :
    ¬ passes i j k paid small (needJanBelow i j k paid small) := by
  rw [switch]; exact lt_irrefl _

/-- The endpoint for a guarantee across the whole repair family is attained.
    The same branch realizes the most restrictive absolute threshold
    for a fixed January amount; no distribution of weights is assumed. -/
def worst (small : Bool) := needJanBelow .byGrowth .byGrowth .spot false small

theorem least_cut (i j : Basis) (k : Denom) (paid small : Bool) :
    worst small ≤ needJanBelow i j k paid small := by
  cases i <;> cases j <;> cases k <;> cases paid <;> cases small <;> decide +kernel

theorem all_repaired_iff (small : Bool) (jan : ℚ) :
    (∀ i j k p, passes i j k p small jan) ↔ jan < worst small := by
  constructor
  · intro h
    exact (switch _ _ _ _ _ _).mp (h .byGrowth .byGrowth .spot false)
  · intro h i j k p
    exact (switch _ _ _ _ _ _).mpr (lt_of_lt_of_le h (least_cut _ _ _ _ _))

theorem feasible_bound (small : Bool) (i j : Basis) :
    0 < worst small ∧ worst small < profit28 i j := by
  cases i <;> cases j <;> cases small <;> decide +kernel

/-- Apply only the change in net contribution from the financing intervention
    to each separate FY28 reconstruction. Uniformly reallocate the revised year.
    No change to the FY27 denominator, other channels or the estimated shares. -/
def channelShock (f : ℚ) :=
  ReportModels.NovemberMechanism.net (ReportModels.NovemberInterventions.finance f) - 397591

def crossedPrice (i j : Basis) (k : Denom) (f : ℚ) :=
  13 * ((profit27 i + 11 * (profit28 i j + channelShock f)) / 12 / count i j k)

def fundingFloor (i j : Basis) (k : Denom) (paid small : Bool) :=
  ((12 * (hurdle small - distribution paid) * count i j k / 13 -
     profit27 i - 11*profit28 i j) * 4 / 33 + 309780) / 387225

theorem crossed_iff (i j : Basis) (k : Denom) (paid small : Bool)
    (f : ℚ) (hi : f ≤ 4/5) :
    hurdle small < crossedPrice i j k f + distribution paid ↔
      fundingFloor i j k paid small < f := by
  unfold crossedPrice channelShock fundingFloor
  rw [ReportModels.NovemberInterventions.finance_net f hi,← sub_lt_iff_lt_add,
      ← mul_div_assoc,lt_div_iff₀ (valid_repairs i j k).1]
  constructor <;> intro h <;> linarith

def maxFunding (small : Bool) := fundingFloor .byGrowth .byGrowth .spot false small

theorem worst_funding (i j : Basis) (k : Denom) (paid small : Bool) :
    0 < fundingFloor i j k paid small ∧
    fundingFloor i j k paid small ≤ maxFunding small ∧ maxFunding small < 4/5 := by
  cases i <;> cases j <;> cases k <;> cases paid <;> cases small <;> decide +kernel

theorem robust_funding_iff (small : Bool) (f : ℚ) (hi : f ≤ 4/5) :
    (∀ i j k paid, hurdle small < crossedPrice i j k f + distribution paid) ↔
      maxFunding small < f := by
  constructor
  · intro h
    exact (crossed_iff _ _ _ _ _ _ hi).mp (h .byGrowth .byGrowth .spot false)
  · intro h i j k paid
    exact (crossed_iff i j k paid small f hi).mpr
      (lt_of_le_of_lt (worst_funding i j k paid small).2.1 h)

theorem funding_matters_across_repairs :
    let f : ℚ := 35/100
    hurdle true < crossedPrice .reported .byMargin .fixed f + distribution true ∧
    ¬ (hurdle true < crossedPrice .byGrowth .byGrowth .spot f + distribution false) := by
  decide +kernel

end ReportModels.NovemberRobust
