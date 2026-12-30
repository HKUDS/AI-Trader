import ResearchCore.ReportBridge
open ResearchCore.SourceAudit ResearchCore.ReportBridge
set_option maxHeartbeats 1800000
namespace Replay
theorem ra49ca9f3f362423d_v1805212e9b05e63c53d3 : (ResearchCore.Finance.growthPercent (160/1 : ℚ) (130/1 : ℚ)) = (-75/4 : ℚ) := by
  decide +kernel
#print axioms ra49ca9f3f362423d_v1805212e9b05e63c53d3
theorem ra49ca9f3f362423d_v72afd94c5cde5aaa1e02 : (ResearchCore.CompanyRevisions.marginFactor (5/1 : ℚ) (-3/1 : ℚ)) = (97/105 : ℚ) := by
  decide +kernel
#print axioms ra49ca9f3f362423d_v72afd94c5cde5aaa1e02
theorem ra49ca9f3f362423d_ve42024fdb604e39892a0 : (ResearchCore.ReportBridge.waccBps (34/5 : ℚ) (79/10 : ℚ)) = (110/1 : ℚ) := by
  decide +kernel
#print axioms ra49ca9f3f362423d_ve42024fdb604e39892a0
theorem ra49ca9f3f362423d_property0 : ∀ s p : ℚ, 0 < s → revised p (-3/1 : ℚ) / revised s (5/1 : ℚ) = p / s * ((1+(-3/1 : ℚ)/100)/(1+(5/1 : ℚ)/100)) := by
  intro s p hs; apply margin_ratio _ _ _ _ hs; decide +kernel
#print axioms ra49ca9f3f362423d_property0
end Replay
