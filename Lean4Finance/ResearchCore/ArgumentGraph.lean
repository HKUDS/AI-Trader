module
public import ResearchCore.Structure

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.ArgumentGraph

inductive NodeKind where
  | locator | reportedClaim | reportedData | assumption | calculation | openModel
  deriving DecidableEq, Repr
inductive EdgeKind where
  | reports | locates | cites | supportsCandidate | qualifiesCandidate | assumes
  | derives | compares | continuation | otherRecorded
  deriving DecidableEq, Repr
structure Edge where
  source : Nat
  target : Nat
  kind : EdgeKind
  deriving DecidableEq, Repr

def Dependency (e : Edge) : Prop := e.kind = .derives
instance (e : Edge) : Decidable (Dependency e) := by unfold Dependency; infer_instance
def EdgeValid (nodes : Array NodeKind) (e : Edge) : Prop :=
  e.source < nodes.size ∧ e.target < nodes.size ∧
    (Dependency e → e.source < e.target ∧ nodes[e.target]? = some .calculation)
instance (nodes : Array NodeKind) (e : Edge) : Decidable (EdgeValid nodes e) := by
  unfold EdgeValid; infer_instance

def checkEdges (nodes : Array NodeKind) (edges : List Edge) : Bool :=
  edges.all (fun e => decide (EdgeValid nodes e))
def EdgesValid (nodes : Array NodeKind) (edges : List Edge) : Prop :=
  ∀ e ∈ edges, EdgeValid nodes e

theorem checkEdges_sound (nodes : Array NodeKind) (edges : List Edge)
    (h : checkEdges nodes edges = true) : EdgesValid nodes edges := by
  intro e he
  exact of_decide_eq_true (List.all_eq_true.mp h e he)

/- Only explicitly declared computational-input edges enter this relation.
   Citation, empirical support and reading-continuation edges do not. -/
inductive DependsOn (edges : List Edge) : Nat → Nat → Prop where
  | direct (e : Edge) (he : e ∈ edges) (hd : Dependency e) : DependsOn edges e.source e.target
  | extend (root : Nat) (e : Edge) (he : e ∈ edges) (hd : Dependency e)
      (previous : DependsOn edges root e.source) : DependsOn edges root e.target

theorem dependency_increases (nodes : Array NodeKind) (edges : List Edge)
    (hv : EdgesValid nodes edges) {a b : Nat} (h : DependsOn edges a b) : a < b := by
  induction h with
  | direct e he hd => exact ((hv e he).2.2 hd).1
  | extend root e he hd previous ih => exact Nat.lt_trans ih (((hv e he).2.2 hd).1)

theorem no_computational_cycle (nodes : Array NodeKind) (edges : List Edge)
    (hv : EdgesValid nodes edges) (n : Nat) : ¬ DependsOn edges n n := by
  intro h
  exact Nat.lt_irrefl n (dependency_increases nodes edges hv h)

def ancestors (rows : Array (List Nat)) (node : Nat) : List Nat := (rows[node]?).getD []
def ClosureClosed (rows : Array (List Nat)) (edges : List Edge) : Prop :=
  ∀ e ∈ edges, Dependency e → e.source ∈ ancestors rows e.target ∧
    ∀ a ∈ ancestors rows e.source, a ∈ ancestors rows e.target

def checkClosure (nodeCount : Nat) (rows : Array (List Nat)) (edges : List Edge) : Bool :=
  -- Traverse the kernel's list representation once. Indexing each row through
  -- List.range made this dimension check quadratic in large source inventories.
  (decide (rows.size = nodeCount) && rows.toList.all
    (fun row => row.all (fun n => decide (n < nodeCount)))) &&
    edges.all (fun e => if Dependency e then
      decide (e.source ∈ ancestors rows e.target) &&
      (ancestors rows e.source).all (fun a => decide (a ∈ ancestors rows e.target)) else true)

theorem checkClosure_sound (count : Nat) (rows : Array (List Nat)) (edges : List Edge)
    (h : checkClosure count rows edges = true) : ClosureClosed rows edges := by
  unfold checkClosure at h
  simp only [Bool.and_eq_true] at h
  intro e he hd
  have hrow := List.all_eq_true.mp h.2 e he
  simp only [ite_eq_left hd, Bool.and_eq_true, decide_eq_true_eq] at hrow
  refine ⟨hrow.1, ?_⟩
  intro a ha
  exact of_decide_eq_true (List.all_eq_true.mp hrow.2 a ha)

theorem checked_closure_row_count (count : Nat) (rows : Array (List Nat)) (edges : List Edge)
    (h : checkClosure count rows edges = true) : rows.size = count := by
  unfold checkClosure at h
  simp only [Bool.and_eq_true] at h
  exact of_decide_eq_true h.1.1

theorem checked_closure_row_bounds (count : Nat) (rows : Array (List Nat)) (edges : List Edge)
    (h : checkClosure count rows edges = true) :
    ∀ row ∈ rows.toList, ∀ n ∈ row, n < count := by
  unfold checkClosure at h
  simp only [Bool.and_eq_true] at h
  intro row hr n hn
  exact of_decide_eq_true (List.all_eq_true.mp (List.all_eq_true.mp h.1.2 row hr) n hn)

theorem closure_bad_row_count_rejected : checkClosure 2 #[[]] [] = false := by decide
theorem closure_out_of_range_ancestor_rejected : checkClosure 1 #[[1]] [] = false := by decide

theorem closure_contains_dependencies (rows : Array (List Nat)) (edges : List Edge)
    (hc : ClosureClosed rows edges) {a b : Nat} (h : DependsOn edges a b) : a ∈ ancestors rows b := by
  induction h with
  | direct e he hd => exact (hc e he hd).1
  | extend root e he hd previous ih => exact (hc e he hd).2 root ih

theorem missing_ancestor_excludes_dependency (rows : Array (List Nat)) (edges : List Edge)
    (hc : ClosureClosed rows edges) (a b : Nat) (ha : a ∉ ancestors rows b) : ¬ DependsOn edges a b := by
  intro h
  exact ha (closure_contains_dependencies rows edges hc h)

structure ReviewStatus where
  sourceBound : Bool
  kernelChecked : Bool
  independentSemanticReview : Bool
  evidenceAdjudicated : Bool
  empiricalCheck : Bool
  deriving DecidableEq, Repr
def conditionalModelChecked (s : ReviewStatus) : Bool := s.sourceBound && s.kernelChecked
def semanticAccepted (s : ReviewStatus) : Bool :=
  (s.sourceBound && s.independentSemanticReview) && s.evidenceAdjudicated
def realisedPredictionAccepted (s : ReviewStatus) : Bool := semanticAccepted s && s.empiricalCheck

theorem semantics_require_independent_review (s : ReviewStatus) (h : semanticAccepted s = true) :
    s.independentSemanticReview = true := by
  simp only [semanticAccepted,Bool.and_eq_true] at h
  exact h.1.2
theorem proof_alone_does_not_accept_semantics :
    conditionalModelChecked ⟨true,true,false,false,false⟩ = true ∧
    semanticAccepted ⟨true,true,false,false,false⟩ = false := by decide

theorem support_cycle_is_not_computation :
    checkEdges #[.reportedClaim,.reportedClaim]
      [⟨0,1,.supportsCandidate⟩,⟨1,0,.supportsCandidate⟩] = true := by decide
theorem computational_cycle_rejected :
    checkEdges #[.calculation,.calculation] [⟨0,1,.derives⟩,⟨1,0,.derives⟩] = false := by decide
theorem deriving_a_reported_fact_rejected :
    checkEdges #[.reportedClaim,.reportedData] [⟨0,1,.derives⟩] = false := by decide

end ResearchCore.ArgumentGraph
