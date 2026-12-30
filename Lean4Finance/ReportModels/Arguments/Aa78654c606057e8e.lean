module
public import ResearchCore.ArgumentGraph
@[expose] public section
set_option autoImplicit false
set_option maxRecDepth 30000
set_option maxHeartbeats 4000000
namespace ReportModels.Arguments.Aa78654c606057e8e
open ResearchCore.ArgumentGraph
-- Frozen reading fbbc1b6e57b5c222249db723e865bd9b7c1f18c18ea4278b66138243736b2186; graph 1b216b7d3aa95adb89207af727c85f44a5678a77bc7df3417737433a6aef0dbc
def nodes : Array NodeKind := #[.reportedData,.reportedData,.calculation,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.locator,.assumption,.assumption,.assumption,.calculation,.assumption,.assumption,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.locator,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim,.reportedClaim]
def edges : List Edge := [⟨0,2,.derives⟩,⟨1,2,.derives⟩,⟨8,41,.locates⟩,⟨11,45,.locates⟩,⟨14,47,.locates⟩,⟨16,0,.locates⟩,⟨16,1,.locates⟩,⟨16,2,.reports⟩,⟨16,38,.reports⟩,⟨16,50,.locates⟩,⟨18,54,.locates⟩,⟨26,56,.locates⟩,⟨28,62,.locates⟩,⟨33,68,.locates⟩,⟨35,2,.assumes⟩,⟨36,2,.assumes⟩,⟨37,2,.assumes⟩,⟨39,38,.assumes⟩,⟨40,38,.assumes⟩,⟨41,42,.reports⟩,⟨41,43,.reports⟩,⟨41,44,.reports⟩,⟨45,46,.reports⟩,⟨47,48,.reports⟩,⟨47,49,.reports⟩,⟨50,51,.reports⟩,⟨50,52,.reports⟩,⟨50,53,.reports⟩,⟨54,55,.reports⟩,⟨56,57,.reports⟩,⟨56,58,.reports⟩,⟨56,59,.reports⟩,⟨56,60,.reports⟩,⟨56,61,.reports⟩,⟨62,63,.reports⟩,⟨62,64,.reports⟩,⟨62,65,.reports⟩,⟨62,66,.reports⟩,⟨62,67,.reports⟩,⟨68,69,.reports⟩,⟨68,70,.reports⟩,⟨68,71,.reports⟩,⟨68,72,.reports⟩,⟨68,73,.reports⟩]
def closureRows : Array (List Nat) := #[[],[],[0,1],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[],[]]
theorem edges_checked : checkEdges nodes edges = true := by decide
theorem edges_valid : EdgesValid nodes edges := checkEdges_sound nodes edges edges_checked
theorem closure_checked : checkClosure nodes.size closureRows edges = true := by decide
theorem closure_valid : ClosureClosed closureRows edges := checkClosure_sound nodes.size closureRows edges closure_checked
theorem no_calc_cycle (n : Nat) : ¬ DependsOn edges n n := no_computational_cycle nodes edges edges_valid n
end ReportModels.Arguments.Aa78654c606057e8e
