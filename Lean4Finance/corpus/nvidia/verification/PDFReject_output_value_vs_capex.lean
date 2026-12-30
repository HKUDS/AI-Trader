module
import ResearchCore.Finance
open ResearchCore.Finance
def c : Context := ⟨"NVIDIA and partners", "production_value", "plan", "four years", .usd, .billion⟩
def a : Quantity c .forecast := ⟨500,"plan"⟩
def b : Quantity {c with metric := "capital_expenditure"} .forecast := ⟨250,"capex"⟩
#check add a b
