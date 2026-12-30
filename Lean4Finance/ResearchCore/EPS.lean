module
public import ResearchCore.Finance

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.EPS
open ResearchCore.Finance

inductive ShareBasis where
  | basic | diluted
  deriving DecidableEq, Repr

structure Frame where
  entity : String
  period : String
  accountingBasis : String
  currency : Currency
  deriving DecidableEq, Repr

/- Amounts use base currency units; share counts use individual shares.
   Input normalization and source interpretation are separate obligations. -/
structure Earnings (frame : Frame) (role : EpistemicRole) where
  amount : ℚ
  source : String

structure WeightedShares (frame : Frame) (basis : ShareBasis) (role : EpistemicRole) where
  count : ℚ
  source : String

structure PerShare (frame : Frame) (basis : ShareBasis) (role : EpistemicRole) where
  value : ℚ
  earningsSource : String
  sharesSource : String

def compute {frame : Frame} {basis : ShareBasis} {role : EpistemicRole}
    (income : Earnings frame role) (shares : WeightedShares frame basis role) : Option (PerShare frame basis role) :=
  if 0 < shares.count then some ⟨income.amount/shares.count,income.source,shares.source⟩ else none

theorem nonpositive_shares_rejected {frame : Frame} {basis : ShareBasis} {role : EpistemicRole}
    (income : Earnings frame role) (shares : WeightedShares frame basis role) (h : shares.count ≤ 0) :
    compute income shares = none := by simp [compute,not_lt.mpr h]

theorem compute_sound {frame : Frame} {basis : ShareBasis} {role : EpistemicRole}
    (income : Earnings frame role) (shares : WeightedShares frame basis role)
    (result : PerShare frame basis role) (h : compute income shares = some result) :
    0 < shares.count ∧ result.value = income.amount/shares.count := by
  by_cases hp : 0 < shares.count
  · simp [compute,hp] at h
    cases h
    exact ⟨hp,rfl⟩
  · simp [compute,hp] at h

end ResearchCore.EPS
