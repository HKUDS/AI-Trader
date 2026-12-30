module
import ResearchCore.Revisions
open ResearchCore.Finance ResearchCore.Revisions
def c : Context := ⟨"NVDA", "revenue", "same-source definition", "FY27e", .usd, .one⟩
def a : Revision c .forecast := ⟨10, "A"⟩
def b : Revision {c with metric := "PATMI"} .forecast := ⟨12, "B"⟩
#check marginFactorTyped a b (by decide)
