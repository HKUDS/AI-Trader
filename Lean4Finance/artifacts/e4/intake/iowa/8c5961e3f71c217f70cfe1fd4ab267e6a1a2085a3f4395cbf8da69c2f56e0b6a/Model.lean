import Std
set_option autoImplicit false
set_option maxHeartbeats 1500000
local notation "ℚ" => Rat
namespace Frozen
def afterTaxDebtCost : ℚ := (96 / 25 : ℚ)
def beta : ℚ := (59 / 25 : ℚ)
def costEquityGoal : ℚ := (761 / 50 : ℚ)
def debtWeight : ℚ := (37 / 50 : ℚ)
def equityRiskPremium : ℚ := (19 / 4 : ℚ)
def equityWeight : ℚ := (4963 / 50 : ℚ)
def riskFreeRate : ℚ := (201 / 50 : ℚ)
def waccGoal : ℚ := (757 / 50 : ℚ)
def capm (rf : ℚ) (betaVal : ℚ) (erpVal : ℚ) : ℚ := (rf + (betaVal * erpVal))
def weightedWacc (eqW : ℚ) (dbtW : ℚ) (costEq : ℚ) (afterTaxDbt : ℚ) : ℚ := (((eqW * costEq) / (100 : ℚ)) + ((dbtW * afterTaxDbt) / (100 : ℚ)))
def waccErrorSquared (eqW : ℚ) (dbtW : ℚ) (costEq : ℚ) (afterTaxDbt : ℚ) (waccTarget : ℚ) : ℚ := (((weightedWacc eqW dbtW costEq afterTaxDbt) - waccTarget) * ((weightedWacc eqW dbtW costEq afterTaxDbt) - waccTarget))
#check (((capm riskFreeRate beta equityRiskPremium) > costEquityGoal) : Prop)
#check (((waccErrorSquared equityWeight debtWeight costEquityGoal afterTaxDebtCost waccGoal) ≤ (((((((1 : ℚ) + (1 : ℚ)) + (1 : ℚ)) + (1 : ℚ)) + (1 : ℚ)) / (100 : ℚ)) * ((((((1 : ℚ) + (1 : ℚ)) + (1 : ℚ)) + (1 : ℚ)) + (1 : ℚ)) / (100 : ℚ)))) : Prop)
end Frozen
