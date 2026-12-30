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
theorem raa61c7e85ce6e2a5_S01 : (ResearchCore.Finance.growthPercent (215938/1 : ℚ) (424153/1 : ℚ)) = (10410750/107969 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_S01
theorem raa61c7e85ce6e2a5_S02 : (ResearchCore.Finance.growthPercent (424153/1 : ℚ) (733933/1 : ℚ)) = (30978000/424153 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_S02
theorem raa61c7e85ce6e2a5_S03 : (ResearchCore.FinancialOntology.marginRate (313347/1 : ℚ) (424153/1 : ℚ)) = (31334700/424153 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_S03
theorem raa61c7e85ce6e2a5_S04 : (ResearchCore.FinancialOntology.marginRate (530365/1 : ℚ) (733933/1 : ℚ)) = (53036500/733933 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_S04
theorem raa61c7e85ce6e2a5_v6fbb7612a91ba5f9d5b4 : (ResearchCore.FinancialOntology.hurdle (12553/100 : ℚ) (10/1 : ℚ)) = (138083/1000 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_v6fbb7612a91ba5f9d5b4
theorem raa61c7e85ce6e2a5_v6c3d996f75ed7918fa6a : (ResearchCore.FinancialOntology.hurdle (12553/100 : ℚ) (15/1 : ℚ)) = (288719/2000 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_v6c3d996f75ed7918fa6a
theorem raa61c7e85ce6e2a5_v86a586b73e1df314fdbb : (ResearchCore.Finance.growthPercent (60922/1 : ℚ) (130497/1 : ℚ)) = (3478750/30461 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_v86a586b73e1df314fdbb
theorem raa61c7e85ce6e2a5_vc1be37c30f07d9eef49b : (ResearchCore.Finance.growthPercent (130497/1 : ℚ) (215938/1 : ℚ)) = (8544100/130497 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_vc1be37c30f07d9eef49b
theorem raa61c7e85ce6e2a5_v0c48760bb87923625300 : (ResearchCore.Finance.growthPercent (215938/1 : ℚ) (424153/1 : ℚ)) = (10410750/107969 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_v0c48760bb87923625300
theorem raa61c7e85ce6e2a5_v1a1afd835a83142808c3 : (ResearchCore.Finance.growthPercent (424153/1 : ℚ) (733933/1 : ℚ)) = (30978000/424153 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_v1a1afd835a83142808c3
theorem raa61c7e85ce6e2a5_vec52450956d01a17fa75 : (ResearchCore.Finance.growthPercent (44958/1 : ℚ) (98505/1 : ℚ)) = (892450/7493 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_vec52450956d01a17fa75
theorem raa61c7e85ce6e2a5_vd3ebeaf780c5b224fd0b : (ResearchCore.Finance.growthPercent (98505/1 : ℚ) (153994/1 : ℚ)) = (1109780/19701 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_vd3ebeaf780c5b224fd0b
theorem raa61c7e85ce6e2a5_v10f8ac8ba3fa6a38dcc3 : (ResearchCore.Finance.growthPercent (153994/1 : ℚ) (313347/1 : ℚ)) = (7967650/76997 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_v10f8ac8ba3fa6a38dcc3
theorem raa61c7e85ce6e2a5_v50d528ce0bc704539434 : (ResearchCore.Finance.growthPercent (313347/1 : ℚ) (530365/1 : ℚ)) = (21701800/313347 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_v50d528ce0bc704539434
theorem raa61c7e85ce6e2a5_v27d8f68bf604d1d670df : (ResearchCore.Finance.growthPercent (38642/1 : ℚ) (88652/1 : ℚ)) = (2500500/19321 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_v27d8f68bf604d1d670df
theorem raa61c7e85ce6e2a5_v1c524f471d3452cf9994 : (ResearchCore.Finance.growthPercent (88652/1 : ℚ) (140142/1 : ℚ)) = (1287250/22163 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_v1c524f471d3452cf9994
theorem raa61c7e85ce6e2a5_vdeef4ee57c245a10816d : (ResearchCore.Finance.growthPercent (140142/1 : ℚ) (281840/1 : ℚ)) = (7084900/70071 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_vdeef4ee57c245a10816d
theorem raa61c7e85ce6e2a5_ve8246f14d4ab8f1ad4f3 : (ResearchCore.Finance.growthPercent (281840/1 : ℚ) (478562/1 : ℚ)) = (491805/7046 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_ve8246f14d4ab8f1ad4f3
theorem raa61c7e85ce6e2a5_v09a56b626f4c605c28f8 : (ResearchCore.Finance.growthPercent (32312/1 : ℚ) (74266/1 : ℚ)) = (524425/4039 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_v09a56b626f4c605c28f8
theorem raa61c7e85ce6e2a5_v2dec59c02f8397919bbb : (ResearchCore.Finance.growthPercent (74266/1 : ℚ) (116996/1 : ℚ)) = (2136500/37133 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_v2dec59c02f8397919bbb
theorem raa61c7e85ce6e2a5_v65616c44a397e6070953 : (ResearchCore.Finance.growthPercent (116996/1 : ℚ) (233714/1 : ℚ)) = (2917950/29249 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_v65616c44a397e6070953
theorem raa61c7e85ce6e2a5_v87ae9843aa06c3f8ca88 : (ResearchCore.Finance.growthPercent (233714/1 : ℚ) (397591/1 : ℚ)) = (8193850/116857 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_v87ae9843aa06c3f8ca88
theorem raa61c7e85ce6e2a5_v011041bdb0c9fc1ce551 : (ResearchCore.Finance.growthPercent (27023/1 : ℚ) (60855/1 : ℚ)) = (3383200/27023 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_v011041bdb0c9fc1ce551
theorem raa61c7e85ce6e2a5_vc131610cc3ae0bbc7e79 : (ResearchCore.Finance.growthPercent (60855/1 : ℚ) (96677/1 : ℚ)) = (716440/12171 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_vc131610cc3ae0bbc7e79
theorem raa61c7e85ce6e2a5_v1c69aabc6c510aa88206 : (ResearchCore.Finance.growthPercent (96677/1 : ℚ) (181115/1 : ℚ)) = (8443800/96677 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_v1c69aabc6c510aa88206
theorem raa61c7e85ce6e2a5_ve741756176ad94def943 : (ResearchCore.Finance.growthPercent (181115/1 : ℚ) (342345/1 : ℚ)) = (3224600/36223 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_ve741756176ad94def943
theorem raa61c7e85ce6e2a5_v06fc6bc7c18cf91942ee : (ResearchCore.Finance.growthPercent (1069/1 : ℚ) (3236/1 : ℚ)) = (216700/1069 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_v06fc6bc7c18cf91942ee
theorem raa61c7e85ce6e2a5_v67f2900a60f45ae9cb52 : (ResearchCore.Finance.growthPercent (3236/1 : ℚ) (6042/1 : ℚ)) = (70150/809 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_v67f2900a60f45ae9cb52
theorem raa61c7e85ce6e2a5_vc3aa6514e448d782a41f : (ResearchCore.Finance.growthPercent (6042/1 : ℚ) (12285/1 : ℚ)) = (104050/1007 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_vc3aa6514e448d782a41f
theorem raa61c7e85ce6e2a5_vb3e6591fab1ffa9d5e89 : (ResearchCore.Finance.growthPercent (12285/1 : ℚ) (15805/1 : ℚ)) = (70400/2457 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_vb3e6591fab1ffa9d5e89
theorem raa61c7e85ce6e2a5_v96cc92b8cb3b5154ee00 : (ResearchCore.FinancialOntology.marginRate (38642/1 : ℚ) (60922/1 : ℚ)) = (1932100/30461 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_v96cc92b8cb3b5154ee00
theorem raa61c7e85ce6e2a5_v94598f6afbe3dd621e11 : (ResearchCore.FinancialOntology.marginRate (88652/1 : ℚ) (130497/1 : ℚ)) = (8865200/130497 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_v94598f6afbe3dd621e11
theorem raa61c7e85ce6e2a5_v55bd94e2cec66d4a4daa : (ResearchCore.FinancialOntology.marginRate (140142/1 : ℚ) (215938/1 : ℚ)) = (7007100/107969 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_v55bd94e2cec66d4a4daa
theorem raa61c7e85ce6e2a5_vcd33d8121cf363e4290d : (ResearchCore.FinancialOntology.marginRate (281840/1 : ℚ) (424153/1 : ℚ)) = (28184000/424153 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_vcd33d8121cf363e4290d
theorem raa61c7e85ce6e2a5_vf4eb54c5a86c39843691 : (ResearchCore.FinancialOntology.marginRate (478562/1 : ℚ) (733933/1 : ℚ)) = (47856200/733933 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_vf4eb54c5a86c39843691
theorem raa61c7e85ce6e2a5_v9f9ca9fa2b5fad1ed0db : (ResearchCore.FinancialOntology.marginRate (32312/1 : ℚ) (60922/1 : ℚ)) = (1615600/30461 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_v9f9ca9fa2b5fad1ed0db
theorem raa61c7e85ce6e2a5_v9de09d1dfa830c9613c7 : (ResearchCore.FinancialOntology.marginRate (74266/1 : ℚ) (130497/1 : ℚ)) = (7426600/130497 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_v9de09d1dfa830c9613c7
theorem raa61c7e85ce6e2a5_v36f9ace24fd030f9adf8 : (ResearchCore.FinancialOntology.marginRate (116996/1 : ℚ) (215938/1 : ℚ)) = (5849800/107969 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_v36f9ace24fd030f9adf8
theorem raa61c7e85ce6e2a5_vb5fb1e20168686904681 : (ResearchCore.FinancialOntology.marginRate (233714/1 : ℚ) (424153/1 : ℚ)) = (23371400/424153 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_vb5fb1e20168686904681
theorem raa61c7e85ce6e2a5_vb3d8a693f2672c39bb6c : (ResearchCore.FinancialOntology.marginRate (397591/1 : ℚ) (733933/1 : ℚ)) = (39759100/733933 : ℚ) := by
  decide +kernel
#print axioms raa61c7e85ce6e2a5_vb3d8a693f2672c39bb6c
theorem raa61c7e85ce6e2a5_table0 : Feasible ⟨(60922/1 : ℚ),(130497/1 : ℚ),(1071/500 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(60922/1 : ℚ),(130497/1 : ℚ),(130497/60922 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms raa61c7e85ce6e2a5_table0
theorem raa61c7e85ce6e2a5_table1 : Feasible ⟨(130497/1 : ℚ),(215938/1 : ℚ),(331/200 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(130497/1 : ℚ),(215938/1 : ℚ),(215938/130497 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms raa61c7e85ce6e2a5_table1
theorem raa61c7e85ce6e2a5_table2 : Feasible ⟨(215938/1 : ℚ),(424153/1 : ℚ),(491/250 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(215938/1 : ℚ),(424153/1 : ℚ),(424153/215938 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms raa61c7e85ce6e2a5_table2
theorem raa61c7e85ce6e2a5_table3 : Feasible ⟨(424153/1 : ℚ),(733933/1 : ℚ),(173/100 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(424153/1 : ℚ),(733933/1 : ℚ),(733933/424153 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms raa61c7e85ce6e2a5_table3
theorem raa61c7e85ce6e2a5_table4 : Feasible ⟨(44958/1 : ℚ),(98505/1 : ℚ),(2191/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(44958/1 : ℚ),(98505/1 : ℚ),(32835/14986 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms raa61c7e85ce6e2a5_table4
theorem raa61c7e85ce6e2a5_table5 : Feasible ⟨(98505/1 : ℚ),(153994/1 : ℚ),(1563/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(98505/1 : ℚ),(153994/1 : ℚ),(153994/98505 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms raa61c7e85ce6e2a5_table5
theorem raa61c7e85ce6e2a5_table6 : MinimalConflict ⟨(153994/1 : ℚ),(313347/1 : ℚ),(507/250 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms raa61c7e85ce6e2a5_table6
theorem raa61c7e85ce6e2a5_table7 : MinimalConflict ⟨(313347/1 : ℚ),(530365/1 : ℚ),(423/250 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms raa61c7e85ce6e2a5_table7
theorem raa61c7e85ce6e2a5_table8 : Feasible ⟨(38642/1 : ℚ),(88652/1 : ℚ),(1147/500 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(38642/1 : ℚ),(88652/1 : ℚ),(44326/19321 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms raa61c7e85ce6e2a5_table8
theorem raa61c7e85ce6e2a5_table9 : MinimalConflict ⟨(88652/1 : ℚ),(140142/1 : ℚ),(1509/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms raa61c7e85ce6e2a5_table9
theorem raa61c7e85ce6e2a5_table10 : MinimalConflict ⟨(140142/1 : ℚ),(281840/1 : ℚ),(101/50 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms raa61c7e85ce6e2a5_table10
theorem raa61c7e85ce6e2a5_table11 : Feasible ⟨(281840/1 : ℚ),(478562/1 : ℚ),(849/500 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(281840/1 : ℚ),(478562/1 : ℚ),(239281/140920 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms raa61c7e85ce6e2a5_table11
theorem raa61c7e85ce6e2a5_table12 : Feasible ⟨(32312/1 : ℚ),(74266/1 : ℚ),(1149/500 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(32312/1 : ℚ),(74266/1 : ℚ),(37133/16156 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms raa61c7e85ce6e2a5_table12
theorem raa61c7e85ce6e2a5_table13 : Feasible ⟨(74266/1 : ℚ),(116996/1 : ℚ),(63/40 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(74266/1 : ℚ),(116996/1 : ℚ),(58498/37133 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms raa61c7e85ce6e2a5_table13
theorem raa61c7e85ce6e2a5_table14 : MinimalConflict ⟨(116996/1 : ℚ),(233714/1 : ℚ),(199/100 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms raa61c7e85ce6e2a5_table14
theorem raa61c7e85ce6e2a5_table15 : MinimalConflict ⟨(233714/1 : ℚ),(397591/1 : ℚ),(851/500 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms raa61c7e85ce6e2a5_table15
theorem raa61c7e85ce6e2a5_table16 : Feasible ⟨(27023/1 : ℚ),(60855/1 : ℚ),(563/250 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(27023/1 : ℚ),(60855/1 : ℚ),(60855/27023 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms raa61c7e85ce6e2a5_table16
theorem raa61c7e85ce6e2a5_table17 : Feasible ⟨(60855/1 : ℚ),(96677/1 : ℚ),(1589/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(60855/1 : ℚ),(96677/1 : ℚ),(96677/60855 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms raa61c7e85ce6e2a5_table17
theorem raa61c7e85ce6e2a5_table18 : MinimalConflict ⟨(96677/1 : ℚ),(181115/1 : ℚ),(1883/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms raa61c7e85ce6e2a5_table18
theorem raa61c7e85ce6e2a5_table19 : MinimalConflict ⟨(181115/1 : ℚ),(342345/1 : ℚ),(237/125 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms raa61c7e85ce6e2a5_table19
theorem raa61c7e85ce6e2a5_table20 : MinimalConflict ⟨(1069/1 : ℚ),(3236/1 : ℚ),(303/100 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms raa61c7e85ce6e2a5_table20
theorem raa61c7e85ce6e2a5_table21 : Feasible ⟨(3236/1 : ℚ),(6042/1 : ℚ),(1867/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(3236/1 : ℚ),(6042/1 : ℚ),(3021/1618 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms raa61c7e85ce6e2a5_table21
theorem raa61c7e85ce6e2a5_table22 : MinimalConflict ⟨(6042/1 : ℚ),(12285/1 : ℚ),(2037/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms raa61c7e85ce6e2a5_table22
theorem raa61c7e85ce6e2a5_table23 : MinimalConflict ⟨(12285/1 : ℚ),(15805/1 : ℚ),(1301/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms raa61c7e85ce6e2a5_table23
theorem raa61c7e85ce6e2a5_table24 : Feasible ⟨(60922/1 : ℚ),(38642/1 : ℚ),(317/500 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(60922/1 : ℚ),(38642/1 : ℚ),(19321/30461 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms raa61c7e85ce6e2a5_table24
theorem raa61c7e85ce6e2a5_table25 : Feasible ⟨(130497/1 : ℚ),(88652/1 : ℚ),(679/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(130497/1 : ℚ),(88652/1 : ℚ),(88652/130497 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms raa61c7e85ce6e2a5_table25
theorem raa61c7e85ce6e2a5_table26 : MinimalConflict ⟨(215938/1 : ℚ),(140142/1 : ℚ),(619/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms raa61c7e85ce6e2a5_table26
theorem raa61c7e85ce6e2a5_table27 : MinimalConflict ⟨(424153/1 : ℚ),(281840/1 : ℚ),(133/200 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms raa61c7e85ce6e2a5_table27
theorem raa61c7e85ce6e2a5_table28 : MinimalConflict ⟨(733933/1 : ℚ),(478562/1 : ℚ),(329/500 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms raa61c7e85ce6e2a5_table28
theorem raa61c7e85ce6e2a5_table29 : Feasible ⟨(60922/1 : ℚ),(32312/1 : ℚ),(53/100 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(60922/1 : ℚ),(32312/1 : ℚ),(16156/30461 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms raa61c7e85ce6e2a5_table29
theorem raa61c7e85ce6e2a5_table30 : Feasible ⟨(130497/1 : ℚ),(74266/1 : ℚ),(569/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(130497/1 : ℚ),(74266/1 : ℚ),(74266/130497 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms raa61c7e85ce6e2a5_table30
theorem raa61c7e85ce6e2a5_table31 : Feasible ⟨(215938/1 : ℚ),(116996/1 : ℚ),(271/500 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(215938/1 : ℚ),(116996/1 : ℚ),(58498/107969 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms raa61c7e85ce6e2a5_table31
theorem raa61c7e85ce6e2a5_table32 : MinimalConflict ⟨(424153/1 : ℚ),(233714/1 : ℚ),(11/20 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms raa61c7e85ce6e2a5_table32
theorem raa61c7e85ce6e2a5_table33 : MinimalConflict ⟨(733933/1 : ℚ),(397591/1 : ℚ),(543/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms raa61c7e85ce6e2a5_table33
theorem raa61c7e85ce6e2a5_cut0 : ∀ d : ℚ, Clears (12553/100 : ℚ) (200/1 : ℚ) (10/1 : ℚ) d ↔ (-61917/1000 : ℚ) < d := by
  intro d; unfold Clears; constructor <;> intro h <;> linarith
#print axioms raa61c7e85ce6e2a5_cut0
theorem raa61c7e85ce6e2a5_base0 : ∀ d v : ℚ, Clears (12553/100 : ℚ) ((13/1 : ℚ) * v) (10/1 : ℚ) d ↔ ((12553/100 : ℚ) * (1+(10/1 : ℚ)/100)-d)/(13/1 : ℚ) < v := by
  intro d v; apply value_iff; decide +kernel
#print axioms raa61c7e85ce6e2a5_base0
theorem raa61c7e85ce6e2a5_floor0 : Forced (fun d => 0 ≤ d) (Clears (12553/100 : ℚ) (200/1 : ℚ) (10/1 : ℚ)) := by
  apply dividend_floor; decide +kernel
#print axioms raa61c7e85ce6e2a5_floor0
theorem raa61c7e85ce6e2a5_cut1 : ∀ d : ℚ, Clears (12553/100 : ℚ) (200/1 : ℚ) (15/1 : ℚ) d ↔ (-111281/2000 : ℚ) < d := by
  intro d; unfold Clears; constructor <;> intro h <;> linarith
#print axioms raa61c7e85ce6e2a5_cut1
theorem raa61c7e85ce6e2a5_base1 : ∀ d v : ℚ, Clears (12553/100 : ℚ) ((13/1 : ℚ) * v) (15/1 : ℚ) d ↔ ((12553/100 : ℚ) * (1+(15/1 : ℚ)/100)-d)/(13/1 : ℚ) < v := by
  intro d v; apply value_iff; decide +kernel
#print axioms raa61c7e85ce6e2a5_base1
theorem raa61c7e85ce6e2a5_floor1 : Forced (fun d => 0 ≤ d) (Clears (12553/100 : ℚ) (200/1 : ℚ) (15/1 : ℚ)) := by
  apply dividend_floor; decide +kernel
#print axioms raa61c7e85ce6e2a5_floor1
theorem raa61c7e85ce6e2a5_times43281ead2ab0c6460ad5 : (20261120 : Nat) > 20261118 := by
  decide
#print axioms raa61c7e85ce6e2a5_times43281ead2ab0c6460ad5
theorem rad04a0d2e43f7060_S1 : (ResearchCore.FinancialOntology.delta (3210/1 : ℚ) (2910/1 : ℚ)) = (300/1 : ℚ) := by
  decide +kernel
#print axioms rad04a0d2e43f7060_S1
theorem rff4c39f445b7288d_calc_pe_discount : (ResearchCore.FinancialOntology.discount (24/1 : ℚ) (28/1 : ℚ)) = (100/7 : ℚ) := by
  decide +kernel
#print axioms rff4c39f445b7288d_calc_pe_discount
theorem rff4c39f445b7288d_calc_pe_ratio : (ResearchCore.FinancialOntology.discount (24/1 : ℚ) (28/1 : ℚ)) = (100/7 : ℚ) := by
  decide +kernel
#print axioms rff4c39f445b7288d_calc_pe_ratio
end Replay
