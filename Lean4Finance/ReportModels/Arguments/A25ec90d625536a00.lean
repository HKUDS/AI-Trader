module
public import ResearchCore.ArgumentGraph
@[expose] public section
set_option autoImplicit false
set_option maxRecDepth 30000
set_option maxHeartbeats 4000000
namespace ReportModels.Arguments.A25ec90d625536a00
open ResearchCore.ArgumentGraph
-- Frozen reading 7705f5ffa889ff17373a743fce8c7a05acc593856fe2a164f30373ead3d03380; graph 930ceaef32215245d0ad9e289863ca121a153a52fea658a911ce68ea6c485716
def nodes : Array NodeKind := #[.reportedData,.reportedData,.calculation,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.assumption,.assumption,.assumption,.calculation,.assumption,.assumption,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim]
def edges : List Edge := [⟨0,2,.derives⟩,⟨1,2,.derives⟩,⟨12,0,.locates⟩,⟨12,1,.locates⟩,⟨12,2,.reports⟩,⟨12,31,.reports⟩,⟨12,34,.locates⟩,⟨16,40,.locates⟩,⟨18,45,.locates⟩,⟨28,2,.assumes⟩,⟨29,2,.assumes⟩,⟨30,2,.assumes⟩,⟨32,31,.assumes⟩,⟨33,31,.assumes⟩,⟨34,35,.reports⟩,⟨34,36,.reports⟩,⟨34,37,.reports⟩,⟨34,38,.reports⟩,⟨34,39,.reports⟩,⟨40,41,.reports⟩,⟨40,42,.reports⟩,⟨40,43,.reports⟩,⟨40,44,.reports⟩,⟨45,46,.reports⟩,⟨45,47,.reports⟩,⟨45,48,.reports⟩,⟨45,49,.reports⟩]
def closureRows : Array (List Nat) := #[[],[],[0,1],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[]]
theorem edges_checked : checkEdges nodes edges = true := by decide
theorem edges_valid : EdgesValid nodes edges := checkEdges_sound nodes edges edges_checked
theorem closure_checked : checkClosure nodes.size closureRows edges = true := by decide
theorem closure_valid : ClosureClosed closureRows edges := checkClosure_sound nodes.size closureRows edges closure_checked
theorem no_calc_cycle (n : Nat) : ¬ DependsOn edges n n := no_computational_cycle nodes edges edges_valid n
end ReportModels.Arguments.A25ec90d625536a00
