module
import ReportModels.CompanyRevisions
open ResearchCore.CompanyRevisions ReportModels
#check strictPB (period:="FY27F") (some (⟨12⟩ : Book "CY27F" .supplied)) 20
