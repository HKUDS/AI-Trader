module
public import ResearchCore.ArgumentGraph
@[expose] public section
set_option autoImplicit false
set_option maxRecDepth 30000
set_option maxHeartbeats 4000000
namespace ReportModels.Arguments.A5423985f9c781b0c
open ResearchCore.ArgumentGraph
-- Frozen reading 4348012592a406b82148f2db21ffcac01f5107b9d6435bcb23328b05f0ed38f4; graph 77389cf8859841662c07bfe3d5180acc8b66eb0abeb2c84775b621caefb32dd3
def nodes : Array NodeKind := #[.reportedData,.reportedData,.calculation,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.assumption,.assumption,.assumption,.calculation,.assumption,.assumption,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim]
def edges : List Edge := [⟨0,2,.derives⟩,⟨1,2,.derives⟩,⟨5,35,.locates⟩,⟨13,0,.locates⟩,⟨13,1,.locates⟩,⟨13,2,.reports⟩,⟨13,32,.reports⟩,⟨13,39,.locates⟩,⟨26,45,.locates⟩,⟨29,2,.assumes⟩,⟨30,2,.assumes⟩,⟨31,2,.assumes⟩,⟨33,32,.assumes⟩,⟨34,32,.assumes⟩,⟨35,36,.reports⟩,⟨35,37,.reports⟩,⟨35,38,.reports⟩,⟨39,40,.reports⟩,⟨39,41,.reports⟩,⟨39,42,.reports⟩,⟨39,43,.reports⟩,⟨39,44,.reports⟩,⟨45,46,.reports⟩,⟨45,47,.reports⟩]
def closureRows : Array (List Nat) := #[[],[],[0,1],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[]]
theorem edges_checked : checkEdges nodes edges = true := by decide
theorem edges_valid : EdgesValid nodes edges := checkEdges_sound nodes edges edges_checked
theorem closure_checked : checkClosure nodes.size closureRows edges = true := by decide
theorem closure_valid : ClosureClosed closureRows edges := checkClosure_sound nodes.size closureRows edges closure_checked
theorem no_calc_cycle (n : Nat) : ¬ DependsOn edges n n := no_computational_cycle nodes edges edges_valid n
end ReportModels.Arguments.A5423985f9c781b0c
