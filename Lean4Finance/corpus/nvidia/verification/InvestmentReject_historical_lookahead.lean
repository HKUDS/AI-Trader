module
import ReportModels.NVDAInvestment
open ResearchCore.InvestmentChain ResearchCore.Finance ReportModels.NVDAInvestment
example : headerDateAvailable=true := by rw [headerDateAvailable_checked]; decide
