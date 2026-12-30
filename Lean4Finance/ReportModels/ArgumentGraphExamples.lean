module
public import ResearchCore.ArgumentGraph
public import ResearchCore.Finance
@[expose] public section
set_option autoImplicit false
namespace ReportModels.ArgumentGraphExamples
open ResearchCore.ArgumentGraph

/- Constructed provenance example, not another independently observed report:
   0 supplied target, 1 multiple, 2 inverse implied EPS, 3 reconstructed target. -/
def inverseNodes : Array NodeKind := #[.reportedData,.reportedData,.calculation,.calculation]
def inverseEdges : List Edge := [⟨0,2,.derives⟩,⟨1,2,.derives⟩,⟨2,3,.derives⟩,⟨1,3,.derives⟩]
def inverseClosure : Array (List Nat) := #[[],[],[0,1],[0,1,2]]
theorem inverse_graph_is_acyclic : checkEdges inverseNodes inverseEdges = true := by decide
theorem inverse_closure_checked : checkClosure 4 inverseClosure inverseEdges = true := by decide
theorem inverse_forward_uses_supplied_target : DependsOn inverseEdges 0 3 := by
  exact DependsOn.extend 0 ⟨2,3,.derives⟩ (by decide) (by decide)
    (DependsOn.direct ⟨0,2,.derives⟩ (by decide) (by decide))
theorem supplied_target_in_footprint : 0 ∈ ancestors inverseClosure 3 := by decide
theorem inverse_forward_returns_given_target (target multiple : ℚ) (hm : multiple ≠ 0) :
    multiple * (target / multiple) = target := by
  calc
    multiple * (target / multiple) = (target / multiple) * multiple := mul_comm _ _
    _ = target := div_mul_cancel₀ target hm
theorem missing_transitive_ancestor_rejected :
    checkClosure 4 #[[],[],[0,1],[1,2]] inverseEdges = false := by decide

def citationEdges : List Edge := [⟨0,1,.cites⟩]
theorem citation_does_not_supply_calculation : ¬ DependsOn citationEdges 0 1 := by
  apply missing_ancestor_excludes_dependency #[[],[]] citationEdges
    (checkClosure_sound 2 #[[],[]] citationEdges (by decide)) 0 1
  decide
theorem dangling_endpoint_rejected :
    checkEdges #[.reportedData,.calculation] [⟨0,2,.derives⟩] = false := by decide
end ReportModels.ArgumentGraphExamples
