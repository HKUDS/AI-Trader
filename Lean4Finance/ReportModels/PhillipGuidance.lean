module
public import ResearchCore.CompanyRevisions
@[expose] public section
set_option autoImplicit false
namespace ReportModels.PhillipGuidance
open ResearchCore.CompanyRevisions ResearchCore.InvestmentChain ResearchCore.Finance
-- Reading SHA-256 bf965d9375d94b57f0a2b4dd7d072ef89697dd8c5c4d8b0ec886bcc34397a899
def src_target : ℚ := (440 : ℚ)
def src_oldTarget : ℚ := (315 : ℚ)
def src_salesDelta : ℚ := (30 : ℚ)
def src_profitDelta : ℚ := (52 : ℚ)
def src_rating : String := "ACCUMULATE"
def src_priorRating : String := "BUY"
def src_wacc : ℚ := (34 / 5 : ℚ)
def src_growth : ℚ := (9 / 2 : ℚ)
def src_guidance : ℚ := (11 : ℚ)
def src_tolerance : ℚ := (2 : ℚ)
def src_consensus : ℚ := (36 / 5 : ℚ)
def src_driver : String := "higher-than-expected growth in Data Centre business and lower-than-expected operating expenses"
def src_risk : String := "recent share price performance"
def salesIndex : ℚ := 100 + src_salesDelta
theorem salesIndex_checked : salesIndex = (130 : ℚ) := by norm_num [salesIndex, src_salesDelta, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def profitIndex : ℚ := 100 + src_profitDelta
theorem profitIndex_checked : profitIndex = (152 : ℚ) := by norm_num [profitIndex, src_profitDelta, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def marginChange : ℚ := 100 * (profitIndex / salesIndex - 1)
theorem marginChange_checked : marginChange = (220 / 13 : ℚ) := by norm_num [marginChange, profitIndex_checked, salesIndex_checked, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def targetChange : ℚ := growthPercent src_oldTarget src_target
theorem targetChange_checked : targetChange = (2500 / 63 : ℚ) := by norm_num [targetChange, src_oldTarget, src_target, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
theorem direction : 1 < marginFactor src_salesDelta src_profitDelta ↔ src_salesDelta < src_profitDelta :=
  margin_rises_iff _ _ (by norm_num [factor,src_salesDelta])
def lowerGuide : ℚ := src_guidance * factor (-src_tolerance)
theorem lowerGuide_checked : lowerGuide = (539 / 50 : ℚ) := by norm_num [lowerGuide, src_guidance, src_tolerance, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def upperGuide : ℚ := src_guidance * factor src_tolerance
theorem upperGuide_checked : upperGuide = (561 / 50 : ℚ) := by norm_num [upperGuide, src_guidance, src_tolerance, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def floorPremium : ℚ := growthPercent src_consensus lowerGuide
theorem floorPremium_checked : floorPremium = (895 / 18 : ℚ) := by norm_num [floorPremium, src_consensus, lowerGuide_checked, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def perCash : ℚ := 100 / (src_wacc - src_growth)
theorem perCash_checked : perCash = (1000 / 23 : ℚ) := by norm_num [perCash, src_wacc, src_growth, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def priceHurdle : ℚ := src_target / src_oldTarget
theorem priceHurdle_checked : priceHurdle = (88 / 63 : ℚ) := by norm_num [priceHurdle, src_target, src_oldTarget, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
theorem priceHurdleIff (p₀ p₁ : ℚ) (h₀ : 0<p₀) (h₁ : 0<p₁) :
    totalReturn src_target p₁ 0 < totalReturn src_oldTarget p₀ 0 ↔ priceHurdle*p₀ < p₁ := by
  rw [higher_target_lower_upside_iff _ _ _ _ h₀ h₁]
  unfold priceHurdle
  rw [div_mul_eq_mul_div, div_lt_iff₀ (by norm_num [src_oldTarget] : 0 < src_oldTarget), mul_comm p₁]
theorem unidentifiedRating : 0 < totalReturn src_target (src_target/2) 0 ∧ totalReturn src_target (2*src_target) 0 < 0 := by norm_num [src_target,totalReturn]
end ReportModels.PhillipGuidance
