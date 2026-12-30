module
import ReportModels.NVDAInvestment
open ResearchCore.InvestmentChain ResearchCore.Finance ReportModels.NVDAInvestment
example : buyCriterion .large 3 100=some true := by norm_num [buyCriterion]
