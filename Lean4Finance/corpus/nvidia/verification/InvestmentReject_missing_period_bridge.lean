module
import ReportModels.NVDAInvestment
open ResearchCore.InvestmentChain ResearchCore.Finance ReportModels.NVDAInvestment
example : missingCalendarAvailable=true := by rw [missingCalendarAvailable_checked]; decide
