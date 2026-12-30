import ResearchCore.ReportBridge
open ResearchCore.SourceAudit ResearchCore.ReportBridge
set_option maxHeartbeats 1800000
namespace Replay
theorem r3c30ebc12ad80d15_s_tp_pct : (ResearchCore.Finance.growthPercent (130/1 : ℚ) (145/1 : ℚ)) = (150/13 : ℚ) := by
  decide +kernel
#print axioms r3c30ebc12ad80d15_s_tp_pct
theorem r3c30ebc12ad80d15_s_wacc_bps : (ResearchCore.ReportBridge.waccBps (79/10 : ℚ) (15/2 : ℚ)) = (-40/1 : ℚ) := by
  decide +kernel
#print axioms r3c30ebc12ad80d15_s_wacc_bps
end Replay
