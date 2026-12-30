module
import ResearchCore.Finance
open ResearchCore.Finance
def ctx : Context := ⟨"NVDA", "revenue", "source-defined", "FY2027(F)", .usd, .million⟩
def q : Quantity ctx .forecast := ⟨100, "test-anchor"⟩
def bad := historicalInput q
