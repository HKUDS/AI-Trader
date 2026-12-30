module
public import ResearchCore.ArgumentGraph
@[expose] public section
set_option autoImplicit false
set_option maxRecDepth 30000
set_option maxHeartbeats 4000000
namespace ReportModels.Arguments.A84597ba83c8ec61f
open ResearchCore.ArgumentGraph
-- Frozen reading 14d54c7910a545f43451d7b310971e4e7724e42cac2049ab71cb44bda97ed016; graph a38971e7af1bee719c4d4f51c51cdbe17c5bfa3d8ecd45e5716090d3e7966cc7
def nodes : Array NodeKind := #[.reportedData,.reportedData,.calculation,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.assumption,.assumption,.assumption,.calculation,.assumption,.assumption,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim]
def edges : List Edge := [⟨0,2,.derives⟩,⟨1,2,.derives⟩,⟨7,0,.locates⟩,⟨7,1,.locates⟩,⟨7,2,.reports⟩,⟨7,39,.reports⟩,⟨7,42,.locates⟩,⟨14,49,.locates⟩,⟨15,52,.locates⟩,⟨19,57,.locates⟩,⟨24,60,.locates⟩,⟨26,62,.locates⟩,⟨31,68,.locates⟩,⟨35,71,.locates⟩,⟨36,2,.assumes⟩,⟨37,2,.assumes⟩,⟨38,2,.assumes⟩,⟨40,39,.assumes⟩,⟨41,39,.assumes⟩,⟨42,43,.reports⟩,⟨42,44,.reports⟩,⟨42,45,.reports⟩,⟨42,46,.reports⟩,⟨42,47,.reports⟩,⟨42,48,.reports⟩,⟨49,50,.reports⟩,⟨49,51,.reports⟩,⟨52,53,.reports⟩,⟨52,54,.reports⟩,⟨52,55,.reports⟩,⟨52,56,.reports⟩,⟨57,58,.reports⟩,⟨57,59,.reports⟩,⟨60,61,.reports⟩,⟨62,63,.reports⟩,⟨62,64,.reports⟩,⟨62,65,.reports⟩,⟨62,66,.reports⟩,⟨62,67,.reports⟩,⟨68,69,.reports⟩,⟨68,70,.reports⟩,⟨71,72,.reports⟩,⟨71,73,.reports⟩,⟨71,74,.reports⟩,⟨71,75,.reports⟩]
def closureRows : Array (List Nat) := #[[],[],[0,1],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[]]
theorem edges_checked : checkEdges nodes edges = true := by decide
theorem edges_valid : EdgesValid nodes edges := checkEdges_sound nodes edges edges_checked
theorem closure_checked : checkClosure nodes.size closureRows edges = true := by decide
theorem closure_valid : ClosureClosed closureRows edges := checkClosure_sound nodes.size closureRows edges closure_checked
theorem no_calc_cycle (n : Nat) : ¬ DependsOn edges n n := no_computational_cycle nodes edges edges_valid n
end ReportModels.Arguments.A84597ba83c8ec61f
