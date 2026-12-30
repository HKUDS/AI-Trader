module
public import ResearchCore.Finance
public import Lean.Elab.Tactic.Omega

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.EvidenceCoverage
open ResearchCore.Finance

inductive MarginMetric where | gross | operating
  deriving DecidableEq, Repr
structure Margin (entity segment : String) (metric : MarginMetric)
    (period : String) (role : EpistemicRole) where
  value : Option ℚ
  source : String

def difference {e s p q : String} {m : MarginMetric} {r : EpistemicRole}
    (previous : Margin e s m p r) (current : Margin e s m q r) : Option ℚ := do
  let a ← previous.value
  let b ← current.value
  pure (b-a)

def nondecreasing (delta : Option ℚ) : Option Bool := delta.map (fun d => decide (0 ≤ d))
theorem missing_comparison_stays_unknown : nondecreasing none = none := rfl

def knownYes : List (Option Bool) → Nat
  | [] => 0
  | some true :: xs => knownYes xs + 1
  | _ :: xs => knownYes xs
def unknown : List (Option Bool) → Nat
  | [] => 0
  | none :: xs => unknown xs + 1
  | some _ :: xs => unknown xs
def trueCount : List Bool → Nat
  | [] => 0
  | true :: xs => trueCount xs + 1
  | false :: xs => trueCount xs
def fill (b : Bool) : List (Option Bool) → List Bool
  | [] => []
  | some v :: xs => v :: fill b xs
  | none :: xs => b :: fill b xs

inductive Completes : List (Option Bool) → List Bool → Prop where
  | nil : Completes [] []
  | known (b : Bool) {xs : List (Option Bool)} {ys : List Bool} :
      Completes xs ys → Completes (some b :: xs) (b :: ys)
  | missing (b : Bool) {xs : List (Option Bool)} {ys : List Bool} :
      Completes xs ys → Completes (none :: xs) (b :: ys)

theorem completion_count_bounds {xs : List (Option Bool)} {ys : List Bool}
    (h : Completes xs ys) :
    knownYes xs ≤ trueCount ys ∧ trueCount ys ≤ knownYes xs + unknown xs := by
  induction h with
  | nil => simp [knownYes, trueCount, unknown]
  | known b _ ih => cases b <;> simp_all [knownYes, trueCount, unknown] <;> omega
  | missing b _ ih => cases b <;> simp_all [knownYes, trueCount, unknown] <;> omega

theorem fill_is_completion (b : Bool) (xs : List (Option Bool)) : Completes xs (fill b xs) := by
  induction xs with
  | nil => exact Completes.nil
  | cons a xs ih =>
    cases a with
    | none => exact Completes.missing b ih
    | some v => exact Completes.known v ih

def Majority (yes total : Nat) : Prop := total < 2*yes
instance (yes total : Nat) : Decidable (Majority yes total) := by unfold Majority; infer_instance

theorem lower_bound_suffices (yes actual total : Nat) (h : yes ≤ actual)
    (hm : Majority yes total) : Majority actual total := by unfold Majority at *; omega
theorem upper_bound_refutes (upper actual total : Nat) (h : actual ≤ upper)
    (hm : ¬ Majority upper total) : ¬ Majority actual total := by unfold Majority at *; omega

end ResearchCore.EvidenceCoverage
