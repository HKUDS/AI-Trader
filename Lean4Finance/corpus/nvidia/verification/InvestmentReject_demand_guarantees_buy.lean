module
import ReportModels.NVDAInvestment
open ResearchCore.InvestmentChain ResearchCore.Finance ReportModels.NVDAInvestment
example : executionStress_buy=true := by rw [executionStress_buy_checked]; decide
