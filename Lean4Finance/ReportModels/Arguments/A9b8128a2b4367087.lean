module
public import ResearchCore.ArgumentGraph
@[expose] public section
set_option autoImplicit false
set_option maxRecDepth 30000
set_option maxHeartbeats 4000000
namespace ReportModels.Arguments.A9b8128a2b4367087
open ResearchCore.ArgumentGraph
-- Frozen reading 2be4175b7672738f40459a6147fd20ac7db080a03812c21af245e0d7753f74b7; graph 79b32e831b216f4967ec0828bb57ca336fd1bc9ea2ee5397ae6686f5799fef17
def nodes : Array NodeKind := #[.reportedData,.reportedData,.calculation,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.assumption,.assumption,.assumption,.calculation,.assumption,.assumption,.calculation,.assumption,.calculation,.assumption,.assumption,.assumption,.calculation,.assumption,.assumption,.assumption,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim]
def edges : List Edge := [⟨0,2,.derives⟩,⟨1,2,.derives⟩,⟨11,0,.locates⟩,⟨11,1,.locates⟩,⟨11,2,.reports⟩,⟨11,33,.reports⟩,⟨11,36,.reports⟩,⟨11,42,.reports⟩,⟨11,46,.locates⟩,⟨17,52,.locates⟩,⟨20,38,.reports⟩,⟨20,58,.locates⟩,⟨23,63,.locates⟩,⟨24,70,.locates⟩,⟨30,2,.assumes⟩,⟨31,2,.assumes⟩,⟨32,2,.assumes⟩,⟨34,33,.assumes⟩,⟨35,33,.assumes⟩,⟨37,36,.assumes⟩,⟨39,38,.assumes⟩,⟨40,38,.assumes⟩,⟨41,38,.assumes⟩,⟨43,42,.assumes⟩,⟨44,42,.assumes⟩,⟨45,42,.assumes⟩,⟨46,47,.reports⟩,⟨46,48,.reports⟩,⟨46,49,.reports⟩,⟨46,50,.reports⟩,⟨46,51,.reports⟩,⟨52,53,.reports⟩,⟨52,54,.reports⟩,⟨52,55,.reports⟩,⟨52,56,.reports⟩,⟨52,57,.reports⟩,⟨58,59,.reports⟩,⟨58,60,.reports⟩,⟨58,61,.reports⟩,⟨58,62,.reports⟩,⟨63,64,.reports⟩,⟨63,65,.reports⟩,⟨63,66,.reports⟩,⟨63,67,.reports⟩,⟨63,68,.reports⟩,⟨63,69,.reports⟩,⟨70,71,.reports⟩,⟨70,72,.reports⟩,⟨70,73,.reports⟩]
def closureRows : Array (List Nat) := #[[],[],[0,1],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[]]
theorem edges_checked : checkEdges nodes edges = true := by decide
theorem edges_valid : EdgesValid nodes edges := checkEdges_sound nodes edges edges_checked
theorem closure_checked : checkClosure nodes.size closureRows edges = true := by decide
theorem closure_valid : ClosureClosed closureRows edges := checkClosure_sound nodes.size closureRows edges closure_checked
theorem no_calc_cycle (n : Nat) : ¬ DependsOn edges n n := no_computational_cycle nodes edges edges_valid n
end ReportModels.Arguments.A9b8128a2b4367087
