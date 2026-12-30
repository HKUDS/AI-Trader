module
public import ResearchCore.ArgumentGraph
@[expose] public section
set_option autoImplicit false
set_option maxRecDepth 30000
set_option maxHeartbeats 4000000
namespace ReportModels.Arguments.A10ecf80dcdfa2619
open ResearchCore.ArgumentGraph
-- Frozen reading 7bd4c7110309f28fa5040de70d4261c93625e324468c54ca17748f7be7067901; graph ccb68eb9a21046fc9c56197560cae4628c19532998fcd6b5fb78bc0ec7be6126
def nodes : Array NodeKind := #[.reportedData,.reportedData,.calculation,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.assumption,.assumption,.assumption,.calculation,.assumption,.assumption,.locator,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim]
def edges : List Edge := [⟨0,2,.derives⟩,⟨1,2,.derives⟩,⟨7,34,.locates⟩,⟨8,37,.locates⟩,⟨17,0,.locates⟩,⟨17,1,.locates⟩,⟨17,2,.reports⟩,⟨17,31,.reports⟩,⟨17,40,.locates⟩,⟨28,2,.assumes⟩,⟨29,2,.assumes⟩,⟨30,2,.assumes⟩,⟨32,31,.assumes⟩,⟨33,31,.assumes⟩,⟨34,35,.reports⟩,⟨34,36,.reports⟩,⟨37,38,.reports⟩,⟨37,39,.reports⟩,⟨40,41,.reports⟩,⟨40,42,.reports⟩,⟨40,43,.reports⟩,⟨40,44,.reports⟩,⟨40,45,.reports⟩,⟨40,46,.reports⟩,⟨40,47,.reports⟩]
def closureRows : Array (List Nat) := #[[],[],[0,1],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[]]
theorem edges_checked : checkEdges nodes edges = true := by decide
theorem edges_valid : EdgesValid nodes edges := checkEdges_sound nodes edges edges_checked
theorem closure_checked : checkClosure nodes.size closureRows edges = true := by decide
theorem closure_valid : ClosureClosed closureRows edges := checkClosure_sound nodes.size closureRows edges closure_checked
theorem no_calc_cycle (n : Nat) : ¬ DependsOn edges n n := no_computational_cycle nodes edges edges_valid n
end ReportModels.Arguments.A10ecf80dcdfa2619
