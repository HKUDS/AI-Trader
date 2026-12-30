module
public import ResearchCore.ArgumentGraph
@[expose] public section
set_option autoImplicit false
set_option maxRecDepth 30000
set_option maxHeartbeats 4000000
namespace ReportModels.Arguments.Aebea1eaa88d228f4
open ResearchCore.ArgumentGraph
-- Frozen reading fb6483ad9140c7d62ffedbd7a144bfe5a76d04da0764b0e88eea626fd76189a5; graph 8e7a536443c21eea19689e89453d748cab3de67a611eb3dbec70f79500930fce
def nodes : Array NodeKind := #[.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.calculation,.assumption,.calculation,.assumption,.calculation,.assumption,.assumption,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim]
def edges : List Edge := [⟨1,38,.locates⟩,⟨3,31,.reports⟩,⟨3,33,.reports⟩,⟨3,35,.reports⟩,⟨3,44,.locates⟩,⟨10,50,.locates⟩,⟨14,53,.locates⟩,⟨21,58,.locates⟩,⟨22,61,.locates⟩,⟨32,31,.assumes⟩,⟨34,33,.assumes⟩,⟨36,35,.assumes⟩,⟨37,35,.assumes⟩,⟨38,39,.reports⟩,⟨38,40,.reports⟩,⟨38,41,.reports⟩,⟨38,42,.reports⟩,⟨38,43,.reports⟩,⟨44,45,.reports⟩,⟨44,46,.reports⟩,⟨44,47,.reports⟩,⟨44,48,.reports⟩,⟨44,49,.reports⟩,⟨50,51,.reports⟩,⟨50,52,.reports⟩,⟨53,54,.reports⟩,⟨53,55,.reports⟩,⟨53,56,.reports⟩,⟨53,57,.reports⟩,⟨58,59,.reports⟩,⟨58,60,.reports⟩,⟨61,62,.reports⟩,⟨61,63,.reports⟩,⟨61,64,.reports⟩,⟨61,65,.reports⟩,⟨61,66,.reports⟩]
def closureRows : Array (List Nat) := #[[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[]]
theorem edges_checked : checkEdges nodes edges = true := by decide
theorem edges_valid : EdgesValid nodes edges := checkEdges_sound nodes edges edges_checked
theorem closure_checked : checkClosure nodes.size closureRows edges = true := by decide
theorem closure_valid : ClosureClosed closureRows edges := checkClosure_sound nodes.size closureRows edges closure_checked
theorem no_calc_cycle (n : Nat) : ¬ DependsOn edges n n := no_computational_cycle nodes edges edges_valid n
end ReportModels.Arguments.Aebea1eaa88d228f4
