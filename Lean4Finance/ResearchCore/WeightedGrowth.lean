module
public import ResearchCore.Finance
public import Mathlib.Tactic.Linarith

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.WeightedGrowth
open ResearchCore.Finance

structure Scope where
  entity : String
  leftMetric : String
  rightMetric : String
  totalMetric : String
  deriving DecidableEq, Repr
structure WeightAt (scope : Scope) (time : Nat) (role : EpistemicRole) where
  value : ℚ
  source : String
  deriving Repr
structure GrowthPair (scope : Scope) (start finish : Nat) (role : EpistemicRole) where
  left : ℚ
  right : ℚ
  source : String
  deriving Repr

def Valid (start finish : Nat) (w a b : ℚ) : Prop :=
  start < finish ∧ 0 ≤ w ∧ w ≤ 1 ∧ 0 < 1+a ∧ 0 < 1+b
instance (start finish : Nat) (w a b : ℚ) : Decidable (Valid start finish w a b) := by
  unfold Valid; infer_instance
def baseLeft (w a : ℚ) : ℚ := w/(1+a)
def baseRight (w b : ℚ) : ℚ := (1-w)/(1+b)
def baseTotal (w a b : ℚ) : ℚ := baseLeft w a + baseRight w b

def fromStart {s : Scope} {t0 t1 : Nat} {r : EpistemicRole}
    (w : WeightAt s t0 r) (g : GrowthPair s t0 t1 r) : Option ℚ :=
  if Valid t0 t1 w.value g.left g.right then some (w.value*g.left+(1-w.value)*g.right) else none

def fromEnd {s : Scope} {t0 t1 : Nat} {r : EpistemicRole}
    (w : WeightAt s t1 r) (g : GrowthPair s t0 t1 r) : Option ℚ :=
  if Valid t0 t1 w.value g.left g.right ∧ 0 < baseTotal w.value g.left g.right then
    some (1/baseTotal w.value g.left g.right-1) else none

def compoundTwo (first second : ℚ) : ℚ := (1+first)*(1+second)-1

/- End-period quantities are normalised to total1, not asserted dollar amounts. -/
theorem reconstructed_end_total (w a b : ℚ) (ha : 0 < 1+a) (hb : 0 < 1+b) :
    baseLeft w a*(1+a)+baseRight w b*(1+b)=1 := by
  simp only [baseLeft,baseRight,div_mul_cancel₀ _ (ne_of_gt ha),div_mul_cancel₀ _ (ne_of_gt hb)]
  linarith

theorem fromEnd_sound {s : Scope} {t0 t1 : Nat} {r : EpistemicRole}
    (w : WeightAt s t1 r) (g : GrowthPair s t0 t1 r) (value : ℚ)
    (h : fromEnd w g = some value) :
    Valid t0 t1 w.value g.left g.right ∧ 0 < baseTotal w.value g.left g.right ∧
      value=1/baseTotal w.value g.left g.right-1 := by
  by_cases hv : Valid t0 t1 w.value g.left g.right ∧ 0 < baseTotal w.value g.left g.right
  · simp only [fromEnd,if_pos hv,Option.some.injEq] at h
    exact ⟨hv.1,hv.2,h.symm⟩
  · simp [fromEnd,hv] at h

theorem growth_minus_one_rejected {s : Scope} {t0 t1 : Nat} {r : EpistemicRole}
    (w : WeightAt s t1 r) (b : ℚ) (label : String) :
    fromEnd w (⟨-1,b,label⟩ : GrowthPair s t0 t1 r) = none := by
  simp [fromEnd,Valid]

end ResearchCore.WeightedGrowth
