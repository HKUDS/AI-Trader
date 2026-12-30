module
import ReportModels.SourceAuditBatch
open ResearchCore.SourceAudit
example : (13 : ℚ) = 9 := by norm_num
example : Clears 100 110 10 0 := by norm_num [Clears]
example : (392144 : ℚ) = 215938 * (1 + 81.2 / 100) := by norm_num
