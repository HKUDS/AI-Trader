module
import ReportModels.NVDAInvestment
open ResearchCore.InvestmentChain ResearchCore.Finance ReportModels.NVDAInvestment
def other : EPS "NVDA" "CY2027" "declared diluted-share proxy" .cny .businessDerived := ⟨1⟩
#check typedTarget other reportPE
