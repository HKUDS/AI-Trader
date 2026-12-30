import ResearchCore.ReportBridge
open ResearchCore.SourceAudit ResearchCore.ReportBridge
set_option maxHeartbeats 1800000
namespace Replay
theorem r3c30ebc12ad80d15_s01 : ((fun a b : ℚ => a - b) (145/1 : ℚ) (130/1 : ℚ)) = (15/1 : ℚ) := by
  decide +kernel
#print axioms r3c30ebc12ad80d15_s01
theorem r3c30ebc12ad80d15_s02 : ((fun a b : ℚ => a / b) ((fun a b : ℚ => a - b) (145/1 : ℚ) (130/1 : ℚ)) (130/1 : ℚ)) = (3/26 : ℚ) := by
  decide +kernel
#print axioms r3c30ebc12ad80d15_s02
theorem r3c30ebc12ad80d15_s03 : (ResearchCore.ReportBridge.waccBps (79/10 : ℚ) (15/2 : ℚ)) = (-40/1 : ℚ) := by
  decide +kernel
#print axioms r3c30ebc12ad80d15_s03
end Replay
