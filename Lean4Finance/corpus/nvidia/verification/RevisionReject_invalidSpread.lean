module
import ReportModels.CompanyRevisions
open ResearchCore.CompanyRevisions ReportModels
example : (perpetuity 100 4 4).isSome = true := by norm_num [perpetuity]
