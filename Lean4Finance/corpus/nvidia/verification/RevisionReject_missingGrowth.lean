module
import ReportModels.CompanyRevisions
open ResearchCore.CompanyRevisions ReportModels
example : PhillipInventory.sourceOnlyAvailable = true := by rw [PhillipInventory.sourceOnlyAvailable_checked]; decide
