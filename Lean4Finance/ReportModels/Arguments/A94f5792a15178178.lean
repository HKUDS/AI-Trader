module
public import ResearchCore.ArgumentGraph
@[expose] public section
set_option autoImplicit false
set_option maxRecDepth 30000
set_option maxHeartbeats 4000000
namespace ReportModels.Arguments.A94f5792a15178178
open ResearchCore.ArgumentGraph
-- Frozen reading 9dd1fc434a193e126cf2defd46ed706da741c04fa5fe7931b8c94ca01c8ca38e; graph 7c6cbac12caea6f191ae41f7da3ef5bdb195760e11d390b77ed60ccf828e0783
def nodes : Array NodeKind := #[.reportedData,.reportedData,.calculation,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.assumption,.assumption,.assumption,.calculation,.assumption,.assumption,.calculation,.assumption,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim]
def edges : List Edge := [⟨0,2,.derives⟩,⟨1,2,.derives⟩,⟨5,37,.locates⟩,⟨6,0,.locates⟩,⟨6,1,.locates⟩,⟨6,2,.reports⟩,⟨6,32,.reports⟩,⟨6,35,.reports⟩,⟨6,42,.locates⟩,⟨14,47,.locates⟩,⟨29,2,.assumes⟩,⟨30,2,.assumes⟩,⟨31,2,.assumes⟩,⟨33,32,.assumes⟩,⟨34,32,.assumes⟩,⟨36,35,.assumes⟩,⟨37,38,.reports⟩,⟨37,39,.reports⟩,⟨37,40,.reports⟩,⟨37,41,.reports⟩,⟨42,43,.reports⟩,⟨42,44,.reports⟩,⟨42,45,.reports⟩,⟨42,46,.reports⟩,⟨47,48,.reports⟩,⟨47,49,.reports⟩,⟨47,50,.reports⟩]
def closureRows : Array (List Nat) := #[[],[],[0,1],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[]]
theorem edges_checked : checkEdges nodes edges = true := by decide
theorem edges_valid : EdgesValid nodes edges := checkEdges_sound nodes edges edges_checked
theorem closure_checked : checkClosure nodes.size closureRows edges = true := by decide
theorem closure_valid : ClosureClosed closureRows edges := checkClosure_sound nodes.size closureRows edges closure_checked
theorem no_calc_cycle (n : Nat) : ¬ DependsOn edges n n := no_computational_cycle nodes edges edges_valid n
end ReportModels.Arguments.A94f5792a15178178
