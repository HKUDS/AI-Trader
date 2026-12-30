module
public import ResearchCore.AggregateMargins

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.AccountingFlows
open ResearchCore.Finance ResearchCore.AggregateMargins

structure Basis where
  entity : String
  consolidationScope : String
  accountingBasis : String
  year : Nat
  currency : Currency
  scale : Scale
  revisionBasis : String
  deriving DecidableEq, Repr
inductive Metric where | revenue | signedCostOfRevenue | totalCosts
  deriving DecidableEq, Repr
inductive Origin where | reported | calculated
  deriving DecidableEq, Repr

/- Month boundaries: 0..3, 0..6, 0..9. Equal labels are the caller's
   encoding, not independent proof that source vintages reconcile. -/
structure Flow (basis : Basis) (metric : Metric) (first last : Nat)
    (role : EpistemicRole) (origin : Origin) where
  value : ℚ
  source : String
  deriving Repr

def SplitValid (first split last : Nat) : Prop := first < split ∧ split < last ∧ last ≤ 12
instance (a b c : Nat) : Decidable (SplitValid a b c) := by unfold SplitValid; infer_instance
def WindowValid (first last : Nat) : Prop := first < last ∧ last ≤ 12
instance (a b : Nat) : Decidable (WindowValid a b) := by unfold WindowValid; infer_instance

def tail {c : Basis} {m : Metric} {a b d : Nat} {r : EpistemicRole} {o1 o2 : Origin}
    (earlier : Flow c m a b r o1) (whole : Flow c m a d r o2) (_valid : SplitValid a b d) :
    Flow c m b d r .calculated := ⟨whole.value-earlier.value,"difference("++whole.source++","++earlier.source++")"⟩
def tail? {c : Basis} {m : Metric} {a b d : Nat} {r : EpistemicRole} {o1 o2 : Origin}
    (earlier : Flow c m a b r o1) (whole : Flow c m a d r o2) : Option (Flow c m b d r .calculated) :=
  if h : SplitValid a b d then some (tail earlier whole h) else none
def reportedOnly {c : Basis} {m : Metric} {a b : Nat} {r : EpistemicRole}
    (x : Flow c m a b r .reported) : ℚ := x.value

def grossMargin {c : Basis} {a b : Nat} {r : EpistemicRole} {o1 o2 : Origin}
    (revenue : Flow c .revenue a b r o1) (cost : Flow c .signedCostOfRevenue a b r o2) : Option ℚ :=
  if WindowValid a b ∧ 0 < revenue.value ∧ cost.value ≤ 0 then
    some (ratioPercent revenue.value (revenue.value+cost.value)) else none
def historicalMargin {c : Basis} {a b : Nat} {o1 o2 : Origin}
    (revenue : Flow c .revenue a b .sourceReportedHistorical o1)
    (cost : Flow c .signedCostOfRevenue a b .sourceReportedHistorical o2) : Option ℚ :=
  grossMargin revenue cost

theorem tail_recombines {c : Basis} {m : Metric} {a b d : Nat} {r : EpistemicRole} {o1 o2 : Origin}
    (earlier : Flow c m a b r o1) (whole : Flow c m a d r o2) (h : SplitValid a b d) :
    earlier.value+(tail earlier whole h).value=whole.value := by dsimp [tail]; ring

theorem three_prefixes_recombine {c : Basis} {m : Metric} {r : EpistemicRole} {o1 o2 o3 : Origin}
    (q1 : Flow c m 0 3 r o1) (half : Flow c m 0 6 r o2) (nine : Flow c m 0 9 r o3) :
    q1.value+(tail q1 half (by decide)).value+(tail half nine (by decide)).value=nine.value := by
  dsimp [tail]; ring

theorem tail_checked_sound {c : Basis} {m : Metric} {a b d : Nat} {r : EpistemicRole} {o1 o2 : Origin}
    (earlier : Flow c m a b r o1) (whole : Flow c m a d r o2)
    (result : Flow c m b d r .calculated) (h : tail? earlier whole=some result) :
    SplitValid a b d ∧ result.value=whole.value-earlier.value := by
  by_cases hv : SplitValid a b d
  · simp only [tail?,dif_pos hv,Option.some.injEq] at h
    subst result; exact ⟨hv,rfl⟩
  · simp [tail?,hv] at h

theorem reversed_prefix_rejected {c : Basis} {m : Metric} {r : EpistemicRole} {o1 o2 : Origin}
    (six : Flow c m 0 6 r o1) (three : Flow c m 0 3 r o2) : tail? six three=none := by
  simp [tail?,SplitValid]

theorem grossMargin_sound {c : Basis} {a b : Nat} {r : EpistemicRole} {o1 o2 : Origin}
    (rev : Flow c .revenue a b r o1) (cost : Flow c .signedCostOfRevenue a b r o2)
    (value : ℚ) (h : grossMargin rev cost=some value) :
    WindowValid a b ∧ 0<rev.value ∧ cost.value≤0 ∧ value=ratioPercent rev.value (rev.value+cost.value) := by
  by_cases hv : WindowValid a b ∧ 0<rev.value ∧ cost.value≤0
  · simp only [grossMargin,ite_eq_left hv,Option.some.injEq] at h
    exact ⟨hv.1,hv.2.1,hv.2.2,h.symm⟩
  · simp [grossMargin,hv] at h

theorem nonpositive_revenue_rejected {c : Basis} {a b : Nat} {r : EpistemicRole} {o1 o2 : Origin}
    (rev : Flow c .revenue a b r o1) (cost : Flow c .signedCostOfRevenue a b r o2)
    (h : rev.value ≤ 0) : grossMargin rev cost=none := by
  simp [grossMargin,not_lt_of_ge h]

theorem positive_signed_cost_rejected {c : Basis} {a b : Nat} {r : EpistemicRole} {o1 o2 : Origin}
    (rev : Flow c .revenue a b r o1) (cost : Flow c .signedCostOfRevenue a b r o2)
    (h : 0 < cost.value) : grossMargin rev cost=none := by
  simp [grossMargin,not_le_of_gt h]

/- Bridge between summing gross profit amounts and revenue-weighting margins.
   No unweighted average and no inference of economic causality is used. -/
theorem weighted_margins_equal_aggregate (r1 r2 r3 c1 c2 c3 : ℚ)
    (h1 : 0<r1) (h2 : 0<r2) (h3 : 0<r3) :
    weighted r1 r2 r3 (ratioPercent r1 (r1+c1)) (ratioPercent r2 (r2+c2))
      (ratioPercent r3 (r3+c3)) = ratioPercent (r1+r2+r3) (r1+c1+r2+c2+r3+c3) := by
  have ht : r1+r2+r3 ≠ 0 := ne_of_gt (by linarith)
  unfold weighted ratioPercent
  field_simp [ne_of_gt h1,ne_of_gt h2,ne_of_gt h3,ht]
  <;> ring

end ResearchCore.AccountingFlows
