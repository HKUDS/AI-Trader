module
public import ResearchCore.ArgumentGraph
@[expose] public section
set_option autoImplicit false
set_option maxRecDepth 30000
set_option maxHeartbeats 4000000
namespace ReportModels.Arguments.A1f9de1512725e453
open ResearchCore.ArgumentGraph
-- Frozen reading 735d1e89d2ad8b541a30de50c513de803ec58568c28af0a50f4b6545e756b1e0; graph 07d77936ffeb8fb487be83ba10010832861074de9ab823d594bfaeac240ab213
def nodes : Array NodeKind := #[.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.calculation,.assumption,.locator,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim]
def edges : List Edge := [⟨15,26,.reports⟩,⟨15,28,.locates⟩,⟨19,31,.locates⟩,⟨20,34,.locates⟩,⟨27,26,.assumes⟩,⟨28,29,.reports⟩,⟨28,30,.reports⟩,⟨31,32,.reports⟩,⟨31,33,.reports⟩,⟨34,35,.reports⟩,⟨34,36,.reports⟩,⟨34,37,.reports⟩]
def closureRows : Array (List Nat) := #[[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[]]
theorem edges_checked : checkEdges nodes edges = true := by decide
theorem edges_valid : EdgesValid nodes edges := checkEdges_sound nodes edges edges_checked
theorem closure_checked : checkClosure nodes.size closureRows edges = true := by decide
theorem closure_valid : ClosureClosed closureRows edges := checkClosure_sound nodes.size closureRows edges closure_checked
theorem no_calc_cycle (n : Nat) : ¬ DependsOn edges n n := no_computational_cycle nodes edges edges_valid n
end ReportModels.Arguments.A1f9de1512725e453
