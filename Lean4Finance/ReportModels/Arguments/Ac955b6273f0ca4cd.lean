module
public import ResearchCore.ArgumentGraph
@[expose] public section
set_option autoImplicit false
set_option maxRecDepth 30000
set_option maxHeartbeats 4000000
namespace ReportModels.Arguments.Ac955b6273f0ca4cd
open ResearchCore.ArgumentGraph
-- Frozen reading b1bab36715b53d74c3e5d05e86d4406439c03c2df98fc93ea79f96554d2aeed9; graph 5efdd970fc3039f87650e35f4a3434822a3d9f00b21105fa8aafb473032806b8
def nodes : Array NodeKind := #[.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.calculation,.assumption,.calculation,.assumption,.calculation,.assumption,.assumption,.locator,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim]
def edges : List Edge := [⟨15,33,.locates⟩,⟨19,36,.locates⟩,⟨22,26,.reports⟩,⟨22,28,.reports⟩,⟨22,30,.reports⟩,⟨22,39,.locates⟩,⟨27,26,.assumes⟩,⟨29,28,.assumes⟩,⟨31,30,.assumes⟩,⟨32,30,.assumes⟩,⟨33,34,.reports⟩,⟨33,35,.reports⟩,⟨36,37,.reports⟩,⟨36,38,.reports⟩,⟨39,40,.reports⟩,⟨39,41,.reports⟩,⟨39,42,.reports⟩,⟨39,43,.reports⟩,⟨39,44,.reports⟩,⟨39,45,.reports⟩]
def closureRows : Array (List Nat) := #[[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[]]
theorem edges_checked : checkEdges nodes edges = true := by decide
theorem edges_valid : EdgesValid nodes edges := checkEdges_sound nodes edges edges_checked
theorem closure_checked : checkClosure nodes.size closureRows edges = true := by decide
theorem closure_valid : ClosureClosed closureRows edges := checkClosure_sound nodes.size closureRows edges closure_checked
theorem no_calc_cycle (n : Nat) : ¬ DependsOn edges n n := no_computational_cycle nodes edges edges_valid n
end ReportModels.Arguments.Ac955b6273f0ca4cd
