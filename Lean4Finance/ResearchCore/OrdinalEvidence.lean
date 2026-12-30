module
public import ResearchCore.Finance

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.OrdinalEvidence

inductive Direction where
  | higher | lower
  deriving DecidableEq, Repr

def BetterEq (d : Direction) (a b : Nat) : Prop :=
  match d with
  | .higher => b ≤ a
  | .lower => a ≤ b

instance (d : Direction) (a b : Nat) : Decidable (BetterEq d a b) := by
  cases d <;> unfold BetterEq <;> infer_instance

/-- The ordered schema and rating-system tag must match before comparison. -/
structure Profile (schema : List String) (system : String) where
  ranks : List Nat
  length_eq : ranks.length = schema.length
  sourceAnchor : String

structure Preferences (schema : List String) where
  directions : List Direction
  length_eq : directions.length = schema.length

inductive WeaklyPreferred : List Direction → List Nat → List Nat → Prop where
  | nil : WeaklyPreferred [] [] []
  | cons {d : Direction} {ds : List Direction} {a b : Nat} {as bs : List Nat} :
      BetterEq d a b → WeaklyPreferred ds as bs → WeaklyPreferred (d::ds) (a::as) (b::bs)

def checkWeak : List Direction → List Nat → List Nat → Bool
  | [], [], [] => true
  | d::ds, a::as, b::bs => decide (BetterEq d a b) && checkWeak ds as bs
  | _, _, _ => false

theorem checkWeak_sound (ds : List Direction) (as bs : List Nat)
    (h : checkWeak ds as bs = true) : WeaklyPreferred ds as bs := by
  induction ds generalizing as bs with
  | nil =>
    cases as <;> cases bs <;> simp [checkWeak] at h
    exact .nil
  | cons d ds ih =>
    cases as with
    | nil => simp [checkWeak] at h
    | cons a as =>
      cases bs with
      | nil => simp [checkWeak] at h
      | cons b bs =>
        simp only [checkWeak, Bool.and_eq_true, decide_eq_true_eq] at h
        exact .cons h.1 (ih as bs h.2)

theorem checkWeak_complete {ds : List Direction} {as bs : List Nat}
    (h : WeaklyPreferred ds as bs) : checkWeak ds as bs = true := by
  induction h with
  | nil => rfl
  | cons hd _ ih => simp [checkWeak, hd, ih]

theorem checkWeak_refl (ds : List Direction) (xs : List Nat)
    (h : ds.length = xs.length) : checkWeak ds xs xs = true := by
  induction ds generalizing xs with
  | nil => cases xs <;> simp_all [checkWeak]
  | cons d ds ih =>
    cases xs with
    | nil => simp at h
    | cons x xs =>
      have hl : ds.length = xs.length := by simpa using h
      cases d <;> simp [checkWeak, BetterEq, ih xs hl]

/-- Only the order relation matters; distances between star counts do not. -/
theorem betterEq_recode (d : Direction) (f : Nat → Nat)
    (h : ∀ x y, f x ≤ f y ↔ x ≤ y) (a b : Nat) :
    BetterEq d (f a) (f b) ↔ BetterEq d a b := by
  cases d with
  | higher => exact h b a
  | lower => exact h a b

theorem checkWeak_recode (ds : List Direction) (as bs : List Nat) (f : Nat → Nat)
    (h : ∀ x y, f x ≤ f y ↔ x ≤ y) :
    checkWeak ds (as.map f) (bs.map f) = checkWeak ds as bs := by
  induction ds generalizing as bs with
  | nil => cases as <;> cases bs <;> rfl
  | cons d ds ih =>
    cases as with
    | nil => cases bs <;> rfl
    | cons a as =>
      cases bs with
      | nil => rfl
      | cons b bs =>
        simp only [List.map_cons, checkWeak, betterEq_recode d f h a b, ih as bs]

def compare {schema : List String} {system : String}
    (preferences : Preferences schema) (a b : Profile schema system) : Bool :=
  checkWeak preferences.directions a.ranks b.ranks

/-- The source's "higher attribute" legend does not supply preferences. -/
def assess {schema : List String} {system : String}
    (preferences : Option (Preferences schema)) (a b : Profile schema system) : Option Bool :=
  preferences.map fun p => compare p a b

theorem missing_preferences_no_verdict {schema : List String} {system : String}
    (a b : Profile schema system) : assess none a b = none := rfl

end ResearchCore.OrdinalEvidence
