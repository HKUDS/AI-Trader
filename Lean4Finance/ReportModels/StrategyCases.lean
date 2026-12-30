module
public import ResearchCore.Strategy
@[expose] public section
set_option autoImplicit false
namespace ReportModels.StrategyCases
open ResearchCore.Strategy ResearchCore.Finance
-- psr-1c896873b1ab:numeric:0; reading SHA256 0d39778d0fc277708bbc19835b0fe2f083aa0c76d463a7a7a9729d67ec4b6cca
theorem S590189897a330a_value : referenceReturn .long (5311 / 50 : ℚ) (9507 / 100 : ℚ) = some (-55750 / 5311 : ℚ) := by
  norm_num [grossPnl, referenceReturn, rewardRisk, growthPercent, ratioPercent, evaluateRatio, compoundPercent, impliedWeight, mixture, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-1c896873b1ab:numeric:1; reading SHA256 0d39778d0fc277708bbc19835b0fe2f083aa0c76d463a7a7a9729d67ec4b6cca
theorem S83622c5333fbe4_value : referenceReturn .long (5311 / 50 : ℚ) (120 / 1 : ℚ) = some (68900 / 5311 : ℚ) := by
  norm_num [grossPnl, referenceReturn, rewardRisk, growthPercent, ratioPercent, evaluateRatio, compoundPercent, impliedWeight, mixture, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-1c896873b1ab:numeric:2; reading SHA256 0d39778d0fc277708bbc19835b0fe2f083aa0c76d463a7a7a9729d67ec4b6cca
theorem S4611ea96db5871_value : rewardRisk .long (5311 / 50 : ℚ) (9507 / 100 : ℚ) (120 / 1 : ℚ) = some (1378 / 1115 : ℚ) := by
  norm_num [grossPnl, referenceReturn, rewardRisk, growthPercent, ratioPercent, evaluateRatio, compoundPercent, impliedWeight, mixture, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-1c896873b1ab:numeric:3; reading SHA256 0d39778d0fc277708bbc19835b0fe2f083aa0c76d463a7a7a9729d67ec4b6cca
theorem Sbbef4d11ffdf93_value : some ((15500 / 1 : ℚ)/(383 / 1 : ℚ)) = some (15500 / 383 : ℚ) := by
  norm_num [grossPnl, referenceReturn, rewardRisk, growthPercent, ratioPercent, evaluateRatio, compoundPercent, impliedWeight, mixture, Within, abs_of_nonneg, abs_of_nonpos]
theorem Sbbef4d11ffdf93_display : ¬ Within (15500 / 383 : ℚ) (43 / 1 : ℚ) (1 / 2 : ℚ) := by
  norm_num [grossPnl, referenceReturn, rewardRisk, growthPercent, ratioPercent, evaluateRatio, compoundPercent, impliedWeight, mixture, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-483a679045a0:numeric:0; reading SHA256 f1049846de30edf90461037cc591257483b433f0fa52a76d918b003065535c87
theorem Sf0b3f063452a60_value : evaluateRatio .growth (83 / 50 : ℚ) (41 / 20 : ℚ) = some (1950 / 83 : ℚ) := by
  norm_num [grossPnl, referenceReturn, rewardRisk, growthPercent, ratioPercent, evaluateRatio, compoundPercent, impliedWeight, mixture, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-483a679045a0:numeric:1; reading SHA256 f1049846de30edf90461037cc591257483b433f0fa52a76d918b003065535c87
theorem Sec165ad7313fae_value : evaluateRatio .growth (2910 / 1 : ℚ) (3210 / 1 : ℚ) = some (1000 / 97 : ℚ) := by
  norm_num [grossPnl, referenceReturn, rewardRisk, growthPercent, ratioPercent, evaluateRatio, compoundPercent, impliedWeight, mixture, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-483a679045a0:numeric:2; reading SHA256 f1049846de30edf90461037cc591257483b433f0fa52a76d918b003065535c87
theorem Scad6ee49f58b2a_value : evaluateRatio .share (3210 / 1 : ℚ) (289 / 1 : ℚ) = some (2890 / 321 : ℚ) := by
  norm_num [grossPnl, referenceReturn, rewardRisk, growthPercent, ratioPercent, evaluateRatio, compoundPercent, impliedWeight, mixture, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-483a679045a0:numeric:3; reading SHA256 f1049846de30edf90461037cc591257483b433f0fa52a76d918b003065535c87
theorem S0aabbcc2a28e14_value : evaluateRatio .growth (289 / 1 : ℚ) (100 / 1 : ℚ) = some (-18900 / 289 : ℚ) := by
  norm_num [grossPnl, referenceReturn, rewardRisk, growthPercent, ratioPercent, evaluateRatio, compoundPercent, impliedWeight, mixture, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-483a679045a0:numeric:4; reading SHA256 f1049846de30edf90461037cc591257483b433f0fa52a76d918b003065535c87
theorem S2029f8bbd366a8_value : some (100*((100 / 1 : ℚ)-(289 / 1 : ℚ))/(3210 / 1 : ℚ)) = some (-630 / 107 : ℚ) := by
  norm_num [grossPnl, referenceReturn, rewardRisk, growthPercent, ratioPercent, evaluateRatio, compoundPercent, impliedWeight, mixture, Within, abs_of_nonneg, abs_of_nonpos]
end ReportModels.StrategyCases
