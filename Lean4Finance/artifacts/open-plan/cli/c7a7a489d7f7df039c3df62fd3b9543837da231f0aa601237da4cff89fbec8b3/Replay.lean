import ResearchCore.ReportBridge
open ResearchCore.SourceAudit ResearchCore.ReportBridge
set_option maxHeartbeats 1800000
namespace Replay
theorem r45c24f501aad0d4d_s_ebitda_growth : (ResearchCore.Finance.growthPercent (140141/1 : ℚ) (263636/1 : ℚ)) = (12349500/140141 : ℚ) := by
  decide +kernel
#print axioms r45c24f501aad0d4d_s_ebitda_growth
theorem r45c24f501aad0d4d_s_fcf_growth : (ResearchCore.Finance.growthPercent (96677/1 : ℚ) (197713/1 : ℚ)) = (10103600/96677 : ℚ) := by
  decide +kernel
#print axioms r45c24f501aad0d4d_s_fcf_growth
theorem r45c24f501aad0d4d_s_gp_growth : (ResearchCore.Finance.growthPercent (153994/1 : ℚ) (294571/1 : ℚ)) = (7028850/76997 : ℚ) := by
  decide +kernel
#print axioms r45c24f501aad0d4d_s_gp_growth
theorem r45c24f501aad0d4d_s_net_margin : (ResearchCore.FinancialOntology.marginRate (217170/1 : ℚ) (392144/1 : ℚ)) = (2714625/49018 : ℚ) := by
  decide +kernel
#print axioms r45c24f501aad0d4d_s_net_margin
theorem r45c24f501aad0d4d_s_np_growth : (ResearchCore.Finance.growthPercent (116996/1 : ℚ) (217170/1 : ℚ)) = (2504350/29249 : ℚ) := by
  decide +kernel
#print axioms r45c24f501aad0d4d_s_np_growth
theorem r45c24f501aad0d4d_s_prevq_rev : ((fun a b : ℚ => a - b) (78000/1 : ℚ) (13000/1 : ℚ)) = (65000/1 : ℚ) := by
  decide +kernel
#print axioms r45c24f501aad0d4d_s_prevq_rev
theorem r45c24f501aad0d4d_s_sales_growth : (ResearchCore.Finance.growthPercent (215938/1 : ℚ) (392144/1 : ℚ)) = (8810300/107969 : ℚ) := by
  decide +kernel
#print axioms r45c24f501aad0d4d_s_sales_growth
theorem r45c24f501aad0d4d_vcc5d6cae39c7cdb92c94 : (ResearchCore.FinancialOntology.hurdle (21951/100 : ℚ) (15/1 : ℚ)) = (504873/2000 : ℚ) := by
  decide +kernel
#print axioms r45c24f501aad0d4d_vcc5d6cae39c7cdb92c94
theorem r45c24f501aad0d4d_v85eaa72c6a6e925ab09d : (ResearchCore.FinancialOntology.hurdle (21951/100 : ℚ) (10/1 : ℚ)) = (241461/1000 : ℚ) := by
  decide +kernel
#print axioms r45c24f501aad0d4d_v85eaa72c6a6e925ab09d
theorem r45c24f501aad0d4d_cut0 : ∀ d : ℚ, Clears (21951/100 : ℚ) (250/1 : ℚ) (15/1 : ℚ) d ↔ (4873/2000 : ℚ) < d := by
  intro d; unfold Clears; constructor <;> intro h <;> linarith
#print axioms r45c24f501aad0d4d_cut0
theorem r45c24f501aad0d4d_base0 : ∀ d v : ℚ, Clears (21951/100 : ℚ) ((20/1 : ℚ) * v) (15/1 : ℚ) d ↔ ((21951/100 : ℚ) * (1+(15/1 : ℚ)/100)-d)/(20/1 : ℚ) < v := by
  intro d v; apply value_iff; decide +kernel
#print axioms r45c24f501aad0d4d_base0
theorem r45c24f501aad0d4d_cut1 : ∀ d : ℚ, Clears (21951/100 : ℚ) (250/1 : ℚ) (10/1 : ℚ) d ↔ (-8539/1000 : ℚ) < d := by
  intro d; unfold Clears; constructor <;> intro h <;> linarith
#print axioms r45c24f501aad0d4d_cut1
theorem r45c24f501aad0d4d_base1 : ∀ d v : ℚ, Clears (21951/100 : ℚ) ((20/1 : ℚ) * v) (10/1 : ℚ) d ↔ ((21951/100 : ℚ) * (1+(10/1 : ℚ)/100)-d)/(20/1 : ℚ) < v := by
  intro d v; apply value_iff; decide +kernel
#print axioms r45c24f501aad0d4d_base1
theorem r45c24f501aad0d4d_floor1 : Forced (fun d => 0 ≤ d) (Clears (21951/100 : ℚ) (250/1 : ℚ) (10/1 : ℚ)) := by
  apply dividend_floor; decide +kernel
#print axioms r45c24f501aad0d4d_floor1
theorem r45c24f501aad0d4d_times141a940d2b9b5c8aac58 : (20260521 : Nat) ≤ 20260525 := by
  decide
#print axioms r45c24f501aad0d4d_times141a940d2b9b5c8aac58
end Replay
