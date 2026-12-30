module
public import ResearchCore.ArgumentGraph
@[expose] public section
set_option autoImplicit false
set_option maxRecDepth 30000
set_option maxHeartbeats 4000000
namespace ReportModels.Arguments.Af6ca04bf21813b40
open ResearchCore.ArgumentGraph
-- Frozen reading 831c44f325d0cb2b8f51297f561d3b50ad9aa711a40a5ba3b7dddf85140e8ef3; graph 934312deb3ddc3fe595b2e5fb5160c190f27d7121b4f724fe414d5523b3b758d
def nodes : Array NodeKind := #[.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim]
def edges : List Edge := [⟨1,24,.locates⟩,⟨6,30,.locates⟩,⟨12,32,.locates⟩,⟨19,37,.locates⟩,⟨24,25,.reports⟩,⟨24,26,.reports⟩,⟨24,27,.reports⟩,⟨24,28,.reports⟩,⟨24,29,.reports⟩,⟨30,31,.reports⟩,⟨32,33,.reports⟩,⟨32,34,.reports⟩,⟨32,35,.reports⟩,⟨32,36,.reports⟩,⟨37,38,.reports⟩,⟨37,39,.reports⟩,⟨37,40,.reports⟩,⟨37,41,.reports⟩]
def closureRows : Array (List Nat) := #[[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[]]
theorem edges_checked : checkEdges nodes edges = true := by decide
theorem edges_valid : EdgesValid nodes edges := checkEdges_sound nodes edges edges_checked
theorem closure_checked : checkClosure nodes.size closureRows edges = true := by decide
theorem closure_valid : ClosureClosed closureRows edges := checkClosure_sound nodes.size closureRows edges closure_checked
theorem no_calc_cycle (n : Nat) : ¬ DependsOn edges n n := no_computational_cycle nodes edges edges_valid n
end ReportModels.Arguments.Af6ca04bf21813b40
