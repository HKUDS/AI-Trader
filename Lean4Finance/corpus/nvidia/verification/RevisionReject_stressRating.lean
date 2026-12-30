module
import ReportModels.CompanyRevisions
open ResearchCore.CompanyRevisions ReportModels
example : DBSMayPB.stressLargeBuy = true := by rw [DBSMayPB.stressLargeBuy_checked]; decide
