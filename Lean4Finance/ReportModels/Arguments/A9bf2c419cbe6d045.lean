module
public import ResearchCore.ArgumentGraph
@[expose] public section
set_option autoImplicit false
set_option maxRecDepth 30000
set_option maxHeartbeats 4000000
namespace ReportModels.Arguments.A9bf2c419cbe6d045
open ResearchCore.ArgumentGraph
-- Frozen reading 3a235f2f85d8d706966871daf3e08be831d10bbe018ad810ac407b6a49050de3; graph bb69a99059219dbb82ee70fbd9e08b83dea20d378fc2130388a786a42d483e01
def nodes : Array NodeKind := #[.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.calculation,.assumption,.assumption,.calculation,.assumption,.calculation,.assumption,.assumption,.assumption,.calculation,.assumption,.assumption,.assumption,.calculation,.assumption,.assumption,.assumption,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim]
def edges : List Edge := [⟨14,44,.locates⟩,⟨17,50,.locates⟩,⟨18,55,.locates⟩,⟨20,27,.reports⟩,⟨20,30,.reports⟩,⟨20,40,.reports⟩,⟨20,59,.locates⟩,⟨26,32,.reports⟩,⟨26,36,.reports⟩,⟨26,66,.locates⟩,⟨28,27,.assumes⟩,⟨29,27,.assumes⟩,⟨31,30,.assumes⟩,⟨33,32,.assumes⟩,⟨34,32,.assumes⟩,⟨35,32,.assumes⟩,⟨37,36,.assumes⟩,⟨38,36,.assumes⟩,⟨39,36,.assumes⟩,⟨41,40,.assumes⟩,⟨42,40,.assumes⟩,⟨43,40,.assumes⟩,⟨44,45,.reports⟩,⟨44,46,.reports⟩,⟨44,47,.reports⟩,⟨44,48,.reports⟩,⟨44,49,.reports⟩,⟨50,51,.reports⟩,⟨50,52,.reports⟩,⟨50,53,.reports⟩,⟨50,54,.reports⟩,⟨55,56,.reports⟩,⟨55,57,.reports⟩,⟨55,58,.reports⟩,⟨59,60,.reports⟩,⟨59,61,.reports⟩,⟨59,62,.reports⟩,⟨59,63,.reports⟩,⟨59,64,.reports⟩,⟨59,65,.reports⟩,⟨66,67,.reports⟩,⟨66,68,.reports⟩,⟨66,69,.reports⟩,⟨66,70,.reports⟩,⟨66,71,.reports⟩]
def closureRows : Array (List Nat) := #[[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[]]
theorem edges_checked : checkEdges nodes edges = true := by decide
theorem edges_valid : EdgesValid nodes edges := checkEdges_sound nodes edges edges_checked
theorem closure_checked : checkClosure nodes.size closureRows edges = true := by decide
theorem closure_valid : ClosureClosed closureRows edges := checkClosure_sound nodes.size closureRows edges closure_checked
theorem no_calc_cycle (n : Nat) : ¬ DependsOn edges n n := no_computational_cycle nodes edges edges_valid n
end ReportModels.Arguments.A9bf2c419cbe6d045
