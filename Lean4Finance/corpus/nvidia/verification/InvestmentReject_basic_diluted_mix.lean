module
import ReportModels.NVDAInvestment
open ResearchCore.InvestmentChain ResearchCore.Finance ReportModels.NVDAInvestment
def basic : EPS "NVDA" "CY2027" "basic shares" .usd .businessDerived := ⟨1⟩
#check typedTarget basic reportPE
