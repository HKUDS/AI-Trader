module
public import ResearchCore.ArgumentGraph
@[expose] public section
set_option autoImplicit false
set_option maxRecDepth 30000
set_option maxHeartbeats 4000000
namespace ReportModels.Arguments.A936f81231acaf146
open ResearchCore.ArgumentGraph
-- Frozen reading b490e2e5ac1e8b57952d6720a01bddfe3f0b123bb804a36b7f119b99c471f5cc; graph 26809e727fd979c73d19f381d5701d622f40fd198abd1b1c3d2246d616d73773
def nodes : Array NodeKind := #[.reportedData,.reportedData,.calculation,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.assumption,.assumption,.assumption,.calculation,.assumption,.assumption,.locator,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim]
def edges : List Edge := [⟨0,2,.derives⟩,⟨1,2,.derives⟩,⟨9,48,.locates⟩,⟨10,0,.locates⟩,⟨10,1,.locates⟩,⟨10,2,.reports⟩,⟨10,45,.reports⟩,⟨10,51,.locates⟩,⟨14,57,.locates⟩,⟨17,62,.locates⟩,⟨20,69,.locates⟩,⟨24,73,.locates⟩,⟨28,78,.locates⟩,⟨32,80,.locates⟩,⟨36,84,.locates⟩,⟨38,88,.locates⟩,⟨40,94,.locates⟩,⟨42,2,.assumes⟩,⟨43,2,.assumes⟩,⟨44,2,.assumes⟩,⟨46,45,.assumes⟩,⟨47,45,.assumes⟩,⟨48,49,.reports⟩,⟨48,50,.reports⟩,⟨51,52,.reports⟩,⟨51,53,.reports⟩,⟨51,54,.reports⟩,⟨51,55,.reports⟩,⟨51,56,.reports⟩,⟨57,58,.reports⟩,⟨57,59,.reports⟩,⟨57,60,.reports⟩,⟨57,61,.reports⟩,⟨62,63,.reports⟩,⟨62,64,.reports⟩,⟨62,65,.reports⟩,⟨62,66,.reports⟩,⟨62,67,.reports⟩,⟨62,68,.reports⟩,⟨69,70,.reports⟩,⟨69,71,.reports⟩,⟨69,72,.reports⟩,⟨73,74,.reports⟩,⟨73,75,.reports⟩,⟨73,76,.reports⟩,⟨73,77,.reports⟩,⟨78,79,.reports⟩,⟨80,81,.reports⟩,⟨80,82,.reports⟩,⟨80,83,.reports⟩,⟨84,85,.reports⟩,⟨84,86,.reports⟩,⟨84,87,.reports⟩,⟨88,89,.reports⟩,⟨88,90,.reports⟩,⟨88,91,.reports⟩,⟨88,92,.reports⟩,⟨88,93,.reports⟩,⟨94,95,.reports⟩,⟨94,96,.reports⟩]
def closureRows : Array (List Nat) := #[[],[],[0,1],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[]]
theorem edges_checked : checkEdges nodes edges = true := by decide
theorem edges_valid : EdgesValid nodes edges := checkEdges_sound nodes edges edges_checked
theorem closure_checked : checkClosure nodes.size closureRows edges = true := by decide
theorem closure_valid : ClosureClosed closureRows edges := checkClosure_sound nodes.size closureRows edges closure_checked
theorem no_calc_cycle (n : Nat) : ¬ DependsOn edges n n := no_computational_cycle nodes edges edges_valid n
end ReportModels.Arguments.A936f81231acaf146
