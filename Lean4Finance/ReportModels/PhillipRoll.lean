module
public import ResearchCore.CompanyRevisions
@[expose] public section
set_option autoImplicit false
namespace ReportModels.PhillipRoll
open ResearchCore.CompanyRevisions ResearchCore.InvestmentChain ResearchCore.Finance
-- Reading SHA-256 96879b71a48533dbee902454667f8a179ad90461626057d7dda0d3dd1098d2c7
def src_target : ℚ := (220 : ℚ)
def src_oldTarget : ℚ := (200 : ℚ)
def src_salesDelta : ℚ := (12 : ℚ)
def src_profitDelta : ℚ := (4 : ℚ)
def src_rating : String := "BUY"
def src_priorRating : String := "ACCUMULATE"
def src_wacc : ℚ := (15 / 2 : ℚ)
def src_growth : ℚ := (21 / 5 : ℚ)
def src_oldGrowth : ℚ := (9 / 2 : ℚ)
def src_pe : ℚ := (24 : ℚ)
def src_peers : ℚ := (28 : ℚ)
def src_discount : ℚ := (13 : ℚ)
def src_driver : String := "as we roll forward our model"
def src_risk : String := "reduced growth visibility beyond 2027e"
def salesIndex : ℚ := 100 + src_salesDelta
theorem salesIndex_checked : salesIndex = (112 : ℚ) := by norm_num [salesIndex, src_salesDelta, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def profitIndex : ℚ := 100 + src_profitDelta
theorem profitIndex_checked : profitIndex = (104 : ℚ) := by norm_num [profitIndex, src_profitDelta, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def marginChange : ℚ := 100 * (profitIndex / salesIndex - 1)
theorem marginChange_checked : marginChange = (-50 / 7 : ℚ) := by norm_num [marginChange, profitIndex_checked, salesIndex_checked, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def targetChange : ℚ := growthPercent src_oldTarget src_target
theorem targetChange_checked : targetChange = (10 : ℚ) := by norm_num [targetChange, src_oldTarget, src_target, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
theorem direction : 1 < marginFactor src_salesDelta src_profitDelta ↔ src_salesDelta < src_profitDelta :=
  margin_rises_iff _ _ (by norm_num [factor,src_salesDelta])
def gChange : ℚ := src_growth - src_oldGrowth
theorem gChange_checked : gChange = (-3 / 10 : ℚ) := by norm_num [gChange, src_growth, src_oldGrowth, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def rollEffect : ℚ := 100 * (tvFactor src_profitDelta src_wacc src_wacc src_oldGrowth src_growth - 1)
theorem rollEffect_checked : rollEffect = (-60 / 11 : ℚ) := by norm_num [rollEffect, src_profitDelta, src_wacc, src_oldGrowth, src_growth, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def pointDiscount : ℚ := 100 * (1 - src_pe / src_peers)
theorem pointDiscount_checked : pointDiscount = (100 / 7 : ℚ) := by norm_num [pointDiscount, src_pe, src_peers, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def discountGap : ℚ := pointDiscount - src_discount
theorem discountGap_checked : discountGap = (9 / 7 : ℚ) := by norm_num [discountGap, pointDiscount_checked, src_discount, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def roundingWitness : Bool := decide (src_pe-1/2 < (609/25 : ℚ) ∧ (609/25 : ℚ) < src_pe+1/2 ∧ 100*(1-609/25/src_peers) = src_discount)
theorem roundingWitness_checked : roundingWitness = true := by norm_num [roundingWitness, src_pe, src_peers, src_discount, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
theorem unidentifiedRating : 0 < totalReturn src_target (src_target/2) 0 ∧ totalReturn src_target (2*src_target) 0 < 0 := by norm_num [src_target,totalReturn]
end ReportModels.PhillipRoll
