module
public import ResearchCore.CompanyRevisions
@[expose] public section
set_option autoImplicit false
namespace ReportModels.PhillipRamp
open ResearchCore.CompanyRevisions ResearchCore.InvestmentChain ResearchCore.Finance
-- Reading SHA-256 416ad87f4f75189e56b5ccda70740bb94c454d58ca36c5f630f7a317ef791c7c
def src_target : ℚ := (130 : ℚ)
def src_oldTarget : ℚ := (160 : ℚ)
def src_salesDelta : ℚ := (5 : ℚ)
def src_profitDelta : ℚ := (-3 : ℚ)
def src_rating : String := "ACCUMULATE"
def src_wacc : ℚ := (79 / 10 : ℚ)
def src_oldWacc : ℚ := (34 / 5 : ℚ)
def src_driver : String := "expected Blackwell ramp until 3Q26e, which is expected to drive revenue growth but lower margins"
def src_risk : String := "short-term uncertainties from tariff/retaliation announcements"
def src_gameShare : ℚ := (9 : ℚ)
def src_gameDrop : ℚ := (-11 : ℚ)
def salesIndex : ℚ := 100 + src_salesDelta
theorem salesIndex_checked : salesIndex = (105 : ℚ) := by norm_num [salesIndex, src_salesDelta, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def profitIndex : ℚ := 100 + src_profitDelta
theorem profitIndex_checked : profitIndex = (97 : ℚ) := by norm_num [profitIndex, src_profitDelta, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def marginChange : ℚ := 100 * (profitIndex / salesIndex - 1)
theorem marginChange_checked : marginChange = (-160 / 21 : ℚ) := by norm_num [marginChange, profitIndex_checked, salesIndex_checked, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def targetChange : ℚ := growthPercent src_oldTarget src_target
theorem targetChange_checked : targetChange = (-75 / 4 : ℚ) := by norm_num [targetChange, src_oldTarget, src_target, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
theorem direction : 1 < marginFactor src_salesDelta src_profitDelta ↔ src_salesDelta < src_profitDelta :=
  margin_rises_iff _ _ (by norm_num [factor,src_salesDelta])
def waccChange : ℚ := src_wacc - src_oldWacc
theorem waccChange_checked : waccChange = (11 / 10 : ℚ) := by norm_num [waccChange, src_wacc, src_oldWacc, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def sourceOnlyAvailable : Bool := (reprice src_profitDelta src_oldWacc src_wacc none none).isSome
theorem sourceOnlyAvailable_checked : sourceOnlyAvailable = false := by norm_num [sourceOnlyAvailable, src_profitDelta, src_oldWacc, src_wacc, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def terminalCase0 : ℚ := 100 * (tvFactor src_profitDelta src_oldWacc src_wacc (0 : ℚ) (0 : ℚ) - 1)
theorem terminalCase0_checked : terminalCase0 = (-1304 / 79 : ℚ) := by norm_num [terminalCase0, src_profitDelta, src_oldWacc, src_wacc, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def terminalCase1 : ℚ := 100 * (tvFactor src_profitDelta src_oldWacc src_wacc (4 : ℚ) (4 : ℚ) - 1)
theorem terminalCase1_checked : terminalCase1 = (-1184 / 39 : ℚ) := by norm_num [terminalCase1, src_profitDelta, src_oldWacc, src_wacc, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def gamePriorShare : ℚ := src_gameShare / factor src_gameDrop
theorem gamePriorShare_checked : gamePriorShare = (900 / 89 : ℚ) := by norm_num [gamePriorShare, src_gameShare, src_gameDrop, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
theorem allGrowthDirection (g : ℚ) (lo : 0 ≤ g) (hi : g ≤ 4) :
    tvFactor src_profitDelta src_oldWacc src_wacc g g < 1 := by
  unfold tvFactor factor src_wacc src_oldWacc src_profitDelta
  have hp : 0 < (79 / 10 : ℚ) - g := by linarith
  rw [div_lt_iff₀ hp]
  linarith
theorem unidentifiedRating : 0 < totalReturn src_target (src_target/2) 0 ∧ totalReturn src_target (2*src_target) 0 < 0 := by norm_num [src_target,totalReturn]
end ReportModels.PhillipRamp
