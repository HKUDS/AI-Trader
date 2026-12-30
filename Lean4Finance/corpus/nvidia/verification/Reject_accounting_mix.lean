module
import ResearchCore.Finance
open ResearchCore.Finance
def ctx : Context := ⟨"NVDA", "revenue", "source-defined", "FY2027(F)", .usd, .million⟩
def q : Quantity ctx .forecast := ⟨100, "test-anchor"⟩
def bad := add q (⟨1, "x"⟩ : Quantity {ctx with accountingBasis := "GAAP"} .forecast)
