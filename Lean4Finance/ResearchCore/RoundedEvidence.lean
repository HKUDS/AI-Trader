module
public import ResearchCore.EvidenceCoverage
public import Mathlib.Tactic.Linarith

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.RoundedEvidence
open ResearchCore.Finance ResearchCore.EvidenceCoverage

/- Margin numbers use printed percentages; differences use percentage points.
   A band is a conditional enclosure, not a statistical confidence interval. -/
structure Band where
  lower : ℚ
  upper : ℚ
  ordered : lower ≤ upper

def around (center radius : ℚ) (hr : 0 ≤ radius) : Band :=
  ⟨center-radius,center+radius,by linarith⟩
def deltaBand (previous current : Band) : Band :=
  ⟨current.lower-previous.upper,current.upper-previous.lower,
    by have hp := previous.ordered; have hc := current.ordered; linarith⟩
def Includes (b : Band) (x : ℚ) : Prop := b.lower ≤ x ∧ x ≤ b.upper
def Permits : Option Band → ℚ → Prop
  | none, _ => False
  | some b, x => Includes b x
instance (b : Band) (x : ℚ) : Decidable (Includes b x) := by unfold Includes; infer_instance
instance (b : Option Band) (x : ℚ) : Decidable (Permits b x) := by
  cases b with
  | none => unfold Permits; infer_instance
  | some b => unfold Permits; infer_instance

theorem delta_encloses (p c : Band) (x y : ℚ) (hp : Includes p x) (hc : Includes c y) :
    Includes (deltaBand p c) (y-x) := by
  rcases hp with ⟨hp0,hp1⟩; rcases hc with ⟨hc0,hc1⟩
  constructor <;> dsimp [Includes,deltaBand] <;> linarith

structure RoundedMargin (entity segment : String) (metric : MarginMetric)
    (period : String) (role : EpistemicRole) where
  value : Option Band
  source : String

def widen {e s p : String} {m : MarginMetric} {r : EpistemicRole}
    (v : Margin e s m p r) (radius : ℚ) (hr : 0 ≤ radius) : RoundedMargin e s m p r :=
  ⟨v.value.map (fun x => around x radius hr),v.source⟩
def difference {e s p q : String} {m : MarginMetric} {r : EpistemicRole}
    (previous : RoundedMargin e s m p r) (current : RoundedMargin e s m q r) : Option Band := do
  let a ← previous.value
  let b ← current.value
  pure (deltaBand a b)

inductive Observation where
  | known (nondecreasing : Bool)
  | uncertain
  | missing
  deriving DecidableEq, Repr
def observe : Option Band → Observation
  | none => .missing
  | some b => if 0 ≤ b.lower then .known true else if b.upper < 0 then .known false else .uncertain
def toPartial : Observation → Option Bool
  | .known b => some b
  | _ => none

theorem known_true_sound (b : Band) (x : ℚ) (hx : Includes b x)
    (h : observe (some b) = .known true) : 0 ≤ x := by
  by_cases hlo : 0 ≤ b.lower
  · exact le_trans hlo hx.1
  · by_cases hhi : b.upper < 0 <;> simp [observe,hlo,hhi] at h

theorem known_false_sound (b : Band) (x : ℚ) (hx : Includes b x)
    (h : observe (some b) = .known false) : x < 0 := by
  by_cases hlo : 0 ≤ b.lower
  · simp [observe,hlo] at h
  · by_cases hhi : b.upper < 0
    · exact lt_of_le_of_lt hx.2 hhi
    · simp [observe,hlo,hhi] at h

theorem rounded_non_decrease_sound (p c : Band) (x y : ℚ)
    (hp : Includes p x) (hc : Includes c y)
    (h : observe (some (deltaBand p c)) = .known true) : x ≤ y := by
  have hs := known_true_sound (deltaBand p c) (y-x) (delta_encloses p c x y hp hc) h
  linarith

theorem uncertainty_has_both_signs (b : Band) (h : observe (some b) = .uncertain) :
    b.lower < 0 ∧ 0 ≤ b.upper := by
  by_cases hlo : 0 ≤ b.lower
  · simp [observe,hlo] at h
  · by_cases hhi : b.upper < 0
    · simp [observe,hlo,hhi] at h
    · exact ⟨lt_of_not_ge hlo,le_of_not_gt hhi⟩

theorem missing_is_not_interval_uncertainty : observe none = .missing ∧
    Observation.missing ≠ Observation.uncertain := by constructor <;> decide

end ResearchCore.RoundedEvidence
