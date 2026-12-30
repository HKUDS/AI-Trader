module
public import ResearchCore.CompanyRevisions
@[expose] public section
set_option autoImplicit false
namespace ReportModels.PhillipInventory
open ResearchCore.CompanyRevisions ResearchCore.InvestmentChain ResearchCore.Finance
-- Reading SHA-256 7b5d048b711b9bcf09da1b26d84b784bba5c318b3e73717a9cfcda46ac681cbb
def src_target : ℚ := (145 : ℚ)
def src_oldTarget : ℚ := (130 : ℚ)
def src_salesDelta : ℚ := (0 : ℚ)
def src_profitDelta : ℚ := (-3 : ℚ)
def src_rating : String := "ACCUMULATE"
def src_wacc : ℚ := (15 / 2 : ℚ)
def src_oldWacc : ℚ := (79 / 10 : ℚ)
def src_driver : String := "one-off US$4.5bn inventory charge from H20 chips"
def src_risk : String := "better clarity of US export impact on Nvidia’s China segment"
def src_charge : ℚ := (9 / 2 : ℚ)
def src_revAttain : ℚ := (21 : ℚ)
def src_patAttain : ℚ := (18 : ℚ)
def salesIndex : ℚ := 100 + src_salesDelta
theorem salesIndex_checked : salesIndex = (100 : ℚ) := by norm_num [salesIndex, src_salesDelta, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def profitIndex : ℚ := 100 + src_profitDelta
theorem profitIndex_checked : profitIndex = (97 : ℚ) := by norm_num [profitIndex, src_profitDelta, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def marginChange : ℚ := 100 * (profitIndex / salesIndex - 1)
theorem marginChange_checked : marginChange = (-3 : ℚ) := by norm_num [marginChange, profitIndex_checked, salesIndex_checked, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def targetChange : ℚ := growthPercent src_oldTarget src_target
theorem targetChange_checked : targetChange = (150 / 13 : ℚ) := by norm_num [targetChange, src_oldTarget, src_target, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
theorem direction : 1 < marginFactor src_salesDelta src_profitDelta ↔ src_salesDelta < src_profitDelta :=
  margin_rises_iff _ _ (by norm_num [factor,src_salesDelta])
def waccChange : ℚ := src_wacc - src_oldWacc
theorem waccChange_checked : waccChange = (-2 / 5 : ℚ) := by norm_num [waccChange, src_wacc, src_oldWacc, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def sourceOnlyAvailable : Bool := (reprice src_profitDelta src_oldWacc src_wacc none none).isSome
theorem sourceOnlyAvailable_checked : sourceOnlyAvailable = false := by norm_num [sourceOnlyAvailable, src_profitDelta, src_oldWacc, src_wacc, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def terminalCase0 : ℚ := 100 * (tvFactor src_profitDelta src_oldWacc src_wacc (0 : ℚ) (0 : ℚ) - 1)
theorem terminalCase0_checked : terminalCase0 = (163 / 75 : ℚ) := by norm_num [terminalCase0, src_profitDelta, src_oldWacc, src_wacc, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def terminalCase1 : ℚ := 100 * (tvFactor src_profitDelta src_oldWacc src_wacc (4 : ℚ) (4 : ℚ) - 1)
theorem terminalCase1_checked : terminalCase1 = (283 / 35 : ℚ) := by norm_num [terminalCase1, src_profitDelta, src_oldWacc, src_wacc, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def attainmentGap : ℚ := src_revAttain - src_patAttain
theorem attainmentGap_checked : attainmentGap = (3 : ℚ) := by norm_num [attainmentGap, src_revAttain, src_patAttain, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
theorem allGrowthDirection (g : ℚ) (lo : 0 ≤ g) (hi : g ≤ 4) :
    tvFactor src_profitDelta src_oldWacc src_wacc g g > 1 := by
  unfold tvFactor factor src_wacc src_oldWacc src_profitDelta
  have hp : 0 < (15 / 2 : ℚ) - g := by linarith
  change (1:ℚ) < _ / _
  rw [lt_div_iff₀ hp]
  linarith
theorem unidentifiedRating : 0 < totalReturn src_target (src_target/2) 0 ∧ totalReturn src_target (2*src_target) 0 < 0 := by norm_num [src_target,totalReturn]
end ReportModels.PhillipInventory
