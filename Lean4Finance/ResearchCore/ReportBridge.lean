module
public import ResearchCore.FinancialOntology

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.ReportBridge

structure Scope where
  issuer : String
  measure : String
  period : String
  currency : String
  unit : String
  basis : String
  shares : String
  policy : String
  deriving DecidableEq

/-- Compare a later report's explicit previous figure against an earlier one.
    Date order alone never licenses substitution. -/
def permits (a b : Scope) (oldDate newDate cutoff : Nat)
    (independent known : Bool) : Bool :=
  decide (a = b ∧ oldDate < newDate ∧ newDate ≤ cutoff) && independent && known

theorem bridge_requires (a b : Scope) (o n c : Nat) (i k : Bool)
    (h : permits a b o n c i k = true) :
    a = b ∧ o < n ∧ n ≤ c ∧ i = true ∧ k = true := by
  simp only [permits, Bool.and_eq_true, decide_eq_true_eq] at h
  exact ⟨h.1.1.1, h.1.1.2.1, h.1.1.2.2, h.1.2, h.2⟩

theorem excludes_future (a b : Scope) (o n c : Nat) (i k : Bool) (h : c < n) :
    permits a b o n c i k = false := by
  simp [permits, Nat.not_le.mpr h]

theorem no_mirror (a b : Scope) (o n c : Nat) (k : Bool) :
    permits a b o n c false k = false := by simp [permits]

theorem no_unknown (a b : Scope) (o n c : Nat) (i : Bool) :
    permits a b o n c i false = false := by simp [permits]

theorem same_measure_change (old prior updated : ℚ) (h : old = prior) :
    ResearchCore.Finance.growthPercent prior updated = ResearchCore.Finance.growthPercent old updated := by rw [h]

/-- Inputs are WACC in percentage units, delta expressed in basis points. -/
def waccBps (prior current : ℚ) := (current - prior) * 100

theorem wacc_recover (prior current : ℚ) :
    prior + waccBps prior current / 100 = current := by unfold waccBps; ring

theorem wacc_positive (prior current : ℚ) :
    0 < waccBps prior current ↔ prior < current := by
  unfold waccBps
  constructor <;> intro h <;> linarith

theorem wacc_chain (a b c : ℚ) :
    waccBps a b + waccBps b c = waccBps a c := by unfold waccBps; ring

end ResearchCore.ReportBridge
