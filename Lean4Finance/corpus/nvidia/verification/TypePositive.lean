module
import ResearchCore.Finance
open ResearchCore.Finance
def ctx : Context := ⟨"NVDA", "revenue", "source-defined", "FY2027(F)", .usd, .million⟩
def q : Quantity ctx .forecast := ⟨100, "test-anchor"⟩
#check add q q
#check convertScale q .billion
