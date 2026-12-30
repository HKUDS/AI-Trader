import Init
namespace Bridges
set_option maxRecDepth 6000
set_option maxHeartbeats 3000000
structure State where
  v_revGrowthYoY_2Q26 : Rat
  v_revShareOfFY26e_2Q26 : Rat
  v_patmiShareOfFY26e_2Q26 : Rat
  v_revGrowthGuid_3Q26e : Rat
  v_h20ImpactPct_2Q26 : Rat
  v_h20Sales_3Q26e : Rat
  v_revGrowthInclH20_3Q26e : Rat
  v_fy27eRevRaise : Rat
  v_fy27ePatmiRaise : Rat
  v_targetPrice : Rat
  v_targetPricePrev : Rat
  v_forwardPE : Rat
  v_historicalAvgPE : Rat
  v_rev2Q26 : Rat
  v_patmi2Q26 : Rat
  v_revFY26e : Rat
  v_patmiFY26e : Rat
  v_rev3Q25 : Rat
  v_h20ContributionGrowth_3Q26e : Rat
  v_forwardEPS : Rat
  v_referencePrice : Rat
theorem bridge0 (w : State) (hr3 : (w.v_revGrowthInclH20_3Q26e = (w.v_revGrowthGuid_3Q26e + w.v_h20ContributionGrowth_3Q26e))) (hr4 : (w.v_h20ContributionGrowth_3Q26e = (w.v_h20Sales_3Q26e / w.v_rev3Q25))) (_ : w.v_rev3Q25 ≠ 0) :
    ((127 / 200 : Rat) ≤ w.v_revGrowthInclH20_3Q26e ∧ w.v_revGrowthInclH20_3Q26e ≤ (129 / 200 : Rat)) ↔ ((127 / 200 : Rat) ≤ (w.v_revGrowthGuid_3Q26e + (w.v_h20Sales_3Q26e / w.v_rev3Q25)) ∧ (w.v_revGrowthGuid_3Q26e + (w.v_h20Sales_3Q26e / w.v_rev3Q25)) ≤ (129 / 200 : Rat)) := by
  rw [hr3, hr4]
#print axioms Bridges.bridge0
theorem bridge1 (w : State) (hr5 : (w.v_forwardPE = (w.v_referencePrice / w.v_forwardEPS))) (_ : w.v_forwardEPS ≠ 0) :
    ((167 / 4 : Rat) ≤ w.v_forwardPE ∧ w.v_forwardPE ≤ (837 / 20 : Rat)) ↔ ((167 / 4 : Rat) ≤ (w.v_referencePrice / w.v_forwardEPS) ∧ (w.v_referencePrice / w.v_forwardEPS) ≤ (837 / 20 : Rat)) := by
  rw [hr5]
#print axioms Bridges.bridge1
end Bridges
