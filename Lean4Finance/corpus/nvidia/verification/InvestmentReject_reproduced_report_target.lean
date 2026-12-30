module
import ReportModels.NVDAInvestment
open ResearchCore.InvestmentChain ResearchCore.Finance ReportModels.NVDAInvestment
example : baseline_target=src_reportedTarget := by norm_num [baseline_target_checked,src_reportedTarget]
