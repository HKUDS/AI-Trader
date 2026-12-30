module
public import ResearchCore.CompanyRevisions
@[expose] public section
set_option autoImplicit false
namespace ReportModels.DBSMayPB
open ResearchCore.CompanyRevisions ResearchCore.InvestmentChain ResearchCore.Finance
-- Reading SHA-256 9b3161e74b5841498a13ad72b17852b1d8b8ff6654446b96c1288f44dd9903a1
def src_salesBase : ℚ := (215938 : ℚ)
def src_salesPlan : ℚ := (392144 : ℚ)
def src_growth : ℚ := (406 / 5 : ℚ)
def src_margin : ℚ := (553 / 10 : ℚ)
def src_netPlan : ℚ := (217170 : ℚ)
def src_dps : ℚ := (7 / 10 : ℚ)
def src_openingPB : ℚ := (168 / 5 : ℚ)
def src_forwardPB : ℚ := (18 : ℚ)
def src_quote : ℚ := (21951 / 100 : ℚ)
def src_marketCap : ℚ := (53121 / 10 : ℚ)
def src_target : ℚ := (250 : ℚ)
def src_peg : ℚ := (20 : ℚ)
def src_large : ℚ := (10 : ℚ)
def src_small : ℚ := (15 : ℚ)
def src_rating : String := "BUY"
def src_driver : String := "the back of rising CAPEX commitment by key hyperscalers, continued"
def src_risk : String := "competition from other chipmakers eyeing."
def src_divRule : String := "*Share price appreciation + dividends"
def src_quoteDate : String := "Closing Price as of 21 May 2026"
def salesPath : ℚ := src_salesBase * factor src_growth
theorem salesPath_checked : salesPath = (48909957 / 125 : ℚ) := by norm_num [salesPath, src_salesBase, src_growth, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def salesGap : ℚ := salesPath - src_salesPlan
theorem salesGap_checked : salesGap = (-108043 / 125 : ℚ) := by norm_num [salesGap, salesPath_checked, src_salesPlan, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def incomePath : ℚ := profit salesPath (src_margin / 100)
theorem incomePath_checked : incomePath = (27047206221 / 125000 : ℚ) := by norm_num [incomePath, salesPath_checked, src_margin, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def incomeGap : ℚ := incomePath - src_netPlan
theorem incomeGap_checked : incomeGap = (-99043779 / 125000 : ℚ) := by norm_num [incomeGap, incomePath_checked, src_netPlan, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def shareProxy : ℚ := src_marketCap * 1000 / src_quote
theorem shareProxy_checked : shareProxy = (177070000 / 7317 : ℚ) := by norm_num [shareProxy, src_marketCap, src_quote, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def earningsPS : ℚ := eps incomePath shareProxy
theorem earningsPS_checked : earningsPS = (197904407919057 / 22133750000000 : ℚ) := by norm_num [earningsPS, incomePath_checked, shareProxy_checked, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def openingBook : ℚ := src_quote / src_openingPB
theorem openingBook_checked : openingBook = (7317 / 1120 : ℚ) := by norm_num [openingBook, src_quote, src_openingPB, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def bookPath : ℚ := rolledBook openingBook earningsPS src_dps 0
theorem bookPath_checked : bookPath = (2289079535120899 / 154936250000000 : ℚ) := by norm_num [bookPath, openingBook_checked, earningsPS_checked, src_dps, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def pathTarget : ℚ := bookPath * src_peg
theorem pathTarget_checked : pathTarget = (2289079535120899 / 7746812500000 : ℚ) := by norm_num [pathTarget, bookPath_checked, src_peg, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def multipleProxy : ℚ := src_quote / src_forwardPB * src_peg
theorem multipleProxy_checked : multipleProxy = (2439 / 10 : ℚ) := by norm_num [multipleProxy, src_quote, src_forwardPB, src_peg, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def targetGap : ℚ := pathTarget - src_target
theorem targetGap_checked : targetGap = (352376410120899 / 7746812500000 : ℚ) := by norm_num [targetGap, pathTarget_checked, src_target, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def impliedBook : ℚ := src_target / src_peg
theorem impliedBook_checked : impliedBook = (25 / 2 : ℚ) := by norm_num [impliedBook, src_target, src_peg, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def sourceOnlyAvailable : Bool := (strictPB (period:="FY27F") none src_peg).isSome
theorem sourceOnlyAvailable_checked : sourceOnlyAvailable = false := by norm_num [sourceOnlyAvailable, src_peg, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def pathReturn : ℚ := totalReturn pathTarget src_quote src_dps
theorem pathReturn_checked : pathReturn = (593999491995899 / 17005028118750 : ℚ) := by norm_num [pathReturn, pathTarget_checked, src_quote, src_dps, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def pathLargeBuy : Bool := decide (src_large < pathReturn)
theorem pathLargeBuy_checked : pathLargeBuy = true := by norm_num [pathLargeBuy, src_large, pathReturn_checked, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def reportedReturn : ℚ := totalReturn src_target src_quote src_dps
theorem reportedReturn_checked : reportedReturn = (311900 / 21951 : ℚ) := by norm_num [reportedReturn, src_target, src_quote, src_dps, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def reportedLargeBuy : Bool := decide (src_large < reportedReturn)
theorem reportedLargeBuy_checked : reportedLargeBuy = true := by norm_num [reportedLargeBuy, src_large, reportedReturn_checked, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def reportedSmallBuy : Bool := decide (src_small < reportedReturn)
theorem reportedSmallBuy_checked : reportedSmallBuy = false := by norm_num [reportedSmallBuy, src_small, reportedReturn_checked, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def stressTarget : ℚ := (bookPath - 3) * src_peg
theorem stressTarget_checked : stressTarget = (1824270785120899 / 7746812500000 : ℚ) := by norm_num [stressTarget, bookPath_checked, src_peg, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def stressReturn : ℚ := totalReturn stressTarget src_quote src_dps
theorem stressReturn_checked : stressReturn = (129190741995899 / 17005028118750 : ℚ) := by norm_num [stressReturn, stressTarget_checked, src_quote, src_dps, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def stressLargeBuy : Bool := decide (src_large < stressReturn)
theorem stressLargeBuy_checked : stressLargeBuy = false := by norm_num [stressLargeBuy, src_large, stressReturn_checked, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
def bookCutoff : ℚ := (src_quote * factor src_large - src_dps) / src_peg
theorem bookCutoff_checked : bookCutoff = (240761 / 20000 : ℚ) := by norm_num [bookCutoff, src_quote, src_large, src_dps, src_peg, factor, growthPercent, profit, eps, totalReturn, rolledBook, strictPB, tvFactor, reprice]
theorem bookBoundary (b : ℚ) : src_large < totalReturn (b*src_peg) src_quote src_dps ↔ bookCutoff < b :=
  book_hurdle_iff b src_peg src_quote src_dps src_large (by norm_num [src_peg]) (by norm_num [src_quote])
theorem turnsUnderStress : pathLargeBuy = true ∧ stressLargeBuy = false := by rw [pathLargeBuy_checked,stressLargeBuy_checked]; decide
end ReportModels.DBSMayPB
