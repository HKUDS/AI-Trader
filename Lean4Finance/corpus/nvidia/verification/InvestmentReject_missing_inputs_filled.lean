module
import ReportModels.NVDAInvestment
open ResearchCore.InvestmentChain ResearchCore.Finance ReportModels.NVDAInvestment
example : sourceOnlyAvailable=true := by rw [sourceOnlyAvailable_checked]; decide
