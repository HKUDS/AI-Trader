module
public import ResearchCore.Finance
public import Mathlib.Tactic.Linarith

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.SourceMeasures
open ResearchCore.Finance

/-- Physical counts have a unit tag and cannot be passed as money. -/
structure CountQuantity (entity unit period : String) (scale : Scale)
    (role : EpistemicRole) where
  value : ℚ
  sourceAnchor : String

def convertCountScale {e u p : String} {s : Scale} {r : EpistemicRole}
    (x : CountQuantity e u p s r) (target : Scale) : CountQuantity e u p target r :=
  ⟨x.value * scaleFactor s / scaleFactor target, x.sourceAnchor⟩

theorem convertCountScale_preserves_base {e u p : String} {s : Scale} {r : EpistemicRole}
    (x : CountQuantity e u p s r) (target : Scale) :
    (convertCountScale x target).value * scaleFactor target = x.value * scaleFactor s := by
  have h : scaleFactor target ≠ 0 := by cases target <;> norm_num [scaleFactor]
  simp [convertCountScale, div_mul_cancel₀ _ h]

def inferEarlierCount {e u p : String} {s : Scale} {r : EpistemicRole}
    (finish : CountQuantity e u p s r) (earlier : String) (rate : ℚ) (periods : Nat)
    (_positiveFactor : 0 < 1+rate/100) (_positivePeriods : 0 < periods) :
    CountQuantity e u earlier s .assumption :=
  ⟨finish.value / (1+rate/100)^periods, finish.sourceAnchor ++ ";inverse conditional baseline"⟩

theorem inverse_count_forward_identity {e u p : String} {s : Scale} {r : EpistemicRole}
    (finish : CountQuantity e u p s r) (earlier : String) (rate : ℚ) (periods : Nat)
    (hf : 0 < 1+rate/100) (hn : 0 < periods) :
    (inferEarlierCount finish earlier rate periods hf hn).value * (1+rate/100)^periods = finish.value := by
  have h : (1+rate/100)^periods ≠ 0 := ne_of_gt (pow_pos hf periods)
  simp [inferEarlierCount, div_mul_cancel₀ _ h]

/-- Printed multipliers are explicit; this adds no currency conversion. -/
structure PrintedQuantity (c : Context) (role : EpistemicRole) (baseUnits : Nat) where
  value : ℚ
  sourceAnchor : String
  positiveUnit : 0 < baseUnits
  contextIsBase : c.scale = .one

def normalize {c : Context} {r : EpistemicRole} {u : Nat}
    (x : PrintedQuantity c r u) (target : Scale) : Quantity {c with scale := target} r :=
  ⟨x.value * (u : ℚ) / scaleFactor target, x.sourceAnchor⟩

theorem normalize_preserves_base {c : Context} {r : EpistemicRole} {u : Nat}
    (x : PrintedQuantity c r u) (target : Scale) :
    (normalize x target).value * scaleFactor target = x.value * (u : ℚ) := by
  have h : scaleFactor target ≠ 0 := by cases target <;> norm_num [scaleFactor]
  simp [normalize, div_mul_cancel₀ _ h]

theorem normalize_preserves_anchor {c : Context} {r : EpistemicRole} {u : Nat}
    (x : PrintedQuantity c r u) (target : Scale) :
    (normalize x target).sourceAnchor = x.sourceAnchor := rfl

/-- Same currency, scale, metric, period and accounting context are required. -/
def difference {c : Context} {ra rb : EpistemicRole}
    (a : Quantity c ra) (b : Quantity c rb) : Quantity c .assumption :=
  ⟨a.value-b.value, a.sourceAnchor ++ ";" ++ b.sourceAnchor⟩

def inferEarlier {c : Context} {r : EpistemicRole}
    (finish : Quantity c r) (earlier : String) (rate : ℚ) (periods : Nat)
    (_positiveFactor : 0 < 1+rate/100) (_positivePeriods : 0 < periods) :
    Quantity {c with period := earlier} .assumption :=
  ⟨finish.value / (1+rate/100)^periods, finish.sourceAnchor ++ ";inverse conditional baseline"⟩

def advance {c : Context} {r : EpistemicRole}
    (start : Quantity c r) (later : String) (rate : ℚ) (periods : Nat) :
    Quantity {c with period := later} .assumption :=
  ⟨start.value*(1+rate/100)^periods, start.sourceAnchor ++ ";conditional forward"⟩

/-- This round trip is an identity, not independent validation of the endpoint. -/
theorem inverse_forward_identity {c : Context} {r : EpistemicRole}
    (finish : Quantity c r) (earlier : String) (rate : ℚ) (periods : Nat)
    (hf : 0 < 1+rate/100) (hn : 0 < periods) :
    (advance (inferEarlier finish earlier rate periods hf hn) c.period rate periods).value = finish.value := by
  have h : (1+rate/100)^periods ≠ 0 := ne_of_gt (pow_pos hf periods)
  simp [advance, inferEarlier, div_mul_cancel₀ _ h]

theorem lower_exceeds_upper_excludes_value (lower upper x : ℚ)
    (hgap : upper < lower) (hl : lower ≤ x) (hu : x ≤ upper) : False := by linarith

def NondecreasingSamples (xs : List (Nat × ℚ)) : Prop :=
  ∀ a ∈ xs, ∀ b ∈ xs, a.1 ≤ b.1 → a.2 ≤ b.2

def checkNondecreasing (xs : List (Nat × ℚ)) : Bool :=
  xs.all fun a => xs.all fun b => decide (a.1 ≤ b.1 → a.2 ≤ b.2)

theorem checkNondecreasing_sound (xs : List (Nat × ℚ))
    (h : checkNondecreasing xs = true) : NondecreasingSamples xs := by
  intro a ha b hb hab
  have hrow := List.all_eq_true.mp h a ha
  have hp := List.all_eq_true.mp hrow b hb
  exact of_decide_eq_true hp hab

theorem decreasing_pair_refutes (xs : List (Nat × ℚ)) (a b : Nat × ℚ)
    (ha : a ∈ xs) (hb : b ∈ xs) (hx : a.1 ≤ b.1) (hy : b.2 < a.2) :
    ¬ NondecreasingSamples xs := by
  intro h
  exact (not_le_of_gt hy) (h a ha b hb hx)

end ResearchCore.SourceMeasures
