module
import ReportModels.NVDAInvestment
open ResearchCore.InvestmentChain ResearchCore.Finance ReportModels.NVDAInvestment
def fiscal : EPS "NVDA" "FY2028" "declared diluted-share proxy" .usd .businessDerived := ⟨1⟩
#check typedTarget fiscal reportPE
