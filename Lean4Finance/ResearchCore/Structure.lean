module
public import Mathlib.Basic.Real.Basic
public import Mathlib.Tactic.NormNum
public import Mathlib.Tactic.Linarith

@[expose] public section
set_option autoImplicit false

namespace ResearchCore

inductive UnitKind where
  | document | page | textLine | tableCandidate | tableCellCandidate | visualObject
  | textSpan | paragraph | listItem | table | tableRow | tableCell | tableHeader
  | image | figure | caption | link | heading | element
  deriving DecidableEq, Repr

structure UnitSummary where
  kind : UnitKind
  parent : Option Nat
  page : Nat
  deriving DecidableEq, Repr

/- These predicates concern the encoded structure only. They do not assert that
   a PDF parser preserved the original meaning, that a source is true, or that
   an unresolved external citation supports a financial conclusion. -/
def UnitValid (pageCount index : Nat) (u : UnitSummary) : Prop :=
  u.page ≤ pageCount ∧
  (match u.parent with
   | none => index = 0 ∧ u.kind = .document ∧ u.page = 0
   | some p => index ≠ 0 ∧ u.kind ≠ .document ∧ p < index)

instance (pages index : Nat) (u : UnitSummary) : Decidable (UnitValid pages index u) := by
  unfold UnitValid
  cases u.parent <;> infer_instance

def checkUnits (pageCount : Nat) (units : List UnitSummary) : Bool :=
  !units.isEmpty && units.zipIdx.all (fun (u, i) => decide (UnitValid pageCount i u))

def UnitsWellFormed (pageCount : Nat) (units : List UnitSummary) : Prop :=
  units ≠ [] ∧ ∀ pair ∈ units.zipIdx, UnitValid pageCount pair.2 pair.1

theorem checkUnits_sound (pageCount : Nat) (units : List UnitSummary)
    (h : checkUnits pageCount units = true) : UnitsWellFormed pageCount units := by
  simp only [checkUnits, Bool.and_eq_true] at h
  constructor
  · intro he
    simp [he] at h
  · intro pair hp
    exact of_decide_eq_true (List.all_eq_true.mp h.2 pair hp)

structure ReferenceSummary where
  source : Nat
  internalTargets : List Nat
  deriving DecidableEq, Repr

def ReferencesWellFormed (unitCount : Nat) (refs : List ReferenceSummary) : Prop :=
  ∀ r ∈ refs, r.source < unitCount ∧ ∀ target ∈ r.internalTargets, target < unitCount

def checkReferences (unitCount : Nat) (refs : List ReferenceSummary) : Bool :=
  refs.all (fun r => decide (r.source < unitCount) &&
    r.internalTargets.all (fun target => decide (target < unitCount)))

theorem checkReferences_sound (unitCount : Nat) (refs : List ReferenceSummary)
    (h : checkReferences unitCount refs = true) : ReferencesWellFormed unitCount refs := by
  intro r hr
  have hrow := List.all_eq_true.mp h r hr
  simp only [Bool.and_eq_true, decide_eq_true_eq] at hrow
  refine ⟨hrow.1, ?_⟩
  intro target ht
  exact of_decide_eq_true (List.all_eq_true.mp hrow.2 target ht)

theorem rejects_forward_parent :
    checkUnits 1 [⟨.document, none, 0⟩, ⟨.textLine, some 2, 1⟩] = false := by decide

theorem rejects_out_of_document_reference :
    checkReferences 2 [⟨1, [2]⟩] = false := by decide

end ResearchCore
