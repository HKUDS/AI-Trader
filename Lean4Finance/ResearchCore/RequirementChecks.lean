module
public import ResearchCore.Finance

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.RequirementChecks

/-- Ordered criteria and framework tag are part of the assessment type. -/
structure Profile (criteria : List String) (framework : String) where
  checks : List (Option Bool)
  length_eq : checks.length = criteria.length
  source : String

def evaluate (xs : List (Option Bool)) : Option Bool :=
  if xs.all (fun x => x == some true) then some true
  else if xs.any (fun x => x == some false) then some false
  else none

def assess {c : List String} {f : String} (x : Profile c f) : Option Bool := evaluate x.checks

def AllKnownMet (xs : List (Option Bool)) : Prop := ∀ x ∈ xs, x = some true

theorem accepted_requires_all_known (xs : List (Option Bool))
    (h : evaluate xs = some true) : AllKnownMet xs := by
  by_cases ht : xs.all (fun x => x == some true) = true
  · intro x hx
    simpa using List.all_eq_true.mp ht x hx
  · simp [evaluate,ht] at h

theorem all_known_accepted (xs : List (Option Bool)) (h : AllKnownMet xs) :
    evaluate xs = some true := by
  have ht : xs.all (fun x => x == some true) = true := by
    apply List.all_eq_true.mpr
    intro x hx
    simp [h x hx]
  simp [evaluate,ht]

theorem missing_prevents_acceptance (xs : List (Option Bool)) (hm : none ∈ xs) :
    evaluate xs ≠ some true := by
  intro h
  have bad := accepted_requires_all_known xs h none hm
  cases bad

theorem threshold_only_is_unknown : evaluate [some true,none,none,none] = none := by decide

theorem met_threshold_with_failed_condition :
    evaluate [some true,some false,some true,some true] = some false := by decide

end ResearchCore.RequirementChecks
