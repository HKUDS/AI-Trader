module
import ReportModels.NVDAInvestment
open ResearchCore.InvestmentChain ResearchCore.Finance ReportModels.NVDAInvestment
def other : EPS "OTHER" "CY2027" "declared diluted-share proxy" .usd .businessDerived := ⟨1⟩
#check typedTarget other reportPE
