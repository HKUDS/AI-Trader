module
public import ResearchCore.Finance
public import Mathlib.Tactic.Linarith

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.SupplyChain
open ResearchCore.Finance

inductive Unit where | chip | trainingServer | nvl72System | gpu | port | cable | cdu | uqd | busbar
  deriving DecidableEq, Repr
structure Count (unit : Unit) (year : Nat) (role : EpistemicRole) where
  value : ℚ
  nonnegative : 0 ≤ value
  source : String
structure Share (unit : Unit) (year : Nat) where
  value : ℚ
  lower : 0 ≤ value
  upper : value ≤ 1
  source : String
structure Per (output input : Unit) where
  value : ℚ
  nonnegative : 0 ≤ value
  source : String
structure USDPrice (unit : Unit) where
  value : ℚ
  nonnegative : 0 ≤ value
  source : String

def allocate {u : Unit} {y : Nat} {r : EpistemicRole} (n : Count u y r) (s : Share u y) : Count u y .assumption :=
  ⟨n.value*s.value,mul_nonneg n.nonnegative s.lower,n.source++";"++s.source⟩
def expand {u v : Unit} {y : Nat} {r : EpistemicRole} (n : Count u y r) (b : Per v u) : Count v y .assumption :=
  ⟨n.value*b.value,mul_nonneg n.nonnegative b.nonnegative,n.source++";"++b.source⟩
def revenueUSD {u : Unit} {y : Nat} {r : EpistemicRole} (n : Count u y r) (s : Share u y) (p : USDPrice u) : ℚ :=
  n.value*s.value*p.value

theorem allocation_bounded {u : Unit} {y : Nat} {r : EpistemicRole} (n : Count u y r) (s : Share u y) :
    (allocate n s).value ≤ n.value := by
  have h := mul_le_mul_of_nonneg_left s.upper n.nonnegative
  simpa [allocate] using h

theorem partial_allocation_bounds (total knownTotal groupKnown extra : ℚ)
    (he0 : 0 ≤ extra) (he1 : extra ≤ total-knownTotal) :
    groupKnown ≤ groupKnown+extra ∧ groupKnown+extra ≤ groupKnown+(total-knownTotal) := by
  constructor <;> linarith

theorem disjoint_sum_incompatible_with_bounds (a b total alo blo thi : ℚ)
    (ha : alo ≤ a) (hb : blo ≤ b) (ht : total ≤ thi) (hgap : thi < alo+blo) :
    a+b ≠ total := by linarith

theorem overlapping_categories_can_reconcile (a b overlap : ℚ) :
    (a+b-overlap)+overlap=a+b := by linarith

theorem revenue_nonnegative {u : Unit} {y : Nat} {r : EpistemicRole}
    (n : Count u y r) (s : Share u y) (p : USDPrice u) : 0 ≤ revenueUSD n s p := by
  exact mul_nonneg (mul_nonneg n.nonnegative s.lower) p.nonnegative

end ResearchCore.SupplyChain
