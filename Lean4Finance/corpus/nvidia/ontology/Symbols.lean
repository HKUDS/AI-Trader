import ResearchCore.FinancialOntology
open ResearchCore
set_option maxHeartbeats 1600000
-- accounting.growth
#check (ResearchCore.Finance.growthPercent : ℚ → ℚ → ℚ)
-- accounting.margin
#check (ResearchCore.FinancialOntology.marginRate : ℚ → ℚ → ℚ)
-- accounting.fcf
#check (ResearchCore.InvestmentChain.freeCash : ℚ → ℚ → ℚ)
-- accounting.eps
#check (ResearchCore.InvestmentChain.eps : ℚ → ℚ → ℚ)
-- accounting.earnings
#check (ResearchCore.InvestmentChain.profit : ℚ → ℚ → ℚ)
-- accounting.book_roll
#check (ResearchCore.CompanyRevisions.rolledBook : ℚ → ℚ → ℚ → ℚ → ℚ)
-- accounting.calendar
#check (ResearchCore.InvestmentChain.periodProfit : ℚ → ℚ → ℚ → ℚ)
-- accounting.attainment
#check (ResearchCore.Finance.ratioPercent : ℚ → ℚ → ℚ)
-- business.delivery
#check (ResearchCore.SourceAudit.fulfill : ℚ → ℚ → ℚ)
-- business.revenue
#check (ResearchCore.InvestmentChain.revenue : ℚ → ℚ → ℚ → ℚ → ℚ → ℚ)
-- business.cash
#check (ResearchCore.InvestmentChain.operatingCash : ℚ → ℚ → ℚ)
-- forecast.increment
#check (ResearchCore.FinancialOntology.contribution : ℚ → ℚ → ℚ)
-- forecast.revise
#check (ResearchCore.SourceAudit.revised : ℚ → ℚ → ℚ)
-- forecast.factor
#check (ResearchCore.CompanyRevisions.factor : ℚ → ℚ)
-- forecast.margin_factor
#check (ResearchCore.CompanyRevisions.marginFactor : ℚ → ℚ → ℚ)
-- valuation.pe
#check (ResearchCore.InvestmentChain.priceTarget : ℚ → ℚ → ℚ)
-- valuation.pb
#check (ResearchCore.FinancialOntology.bvTarget : ℚ → ℚ → ℚ)
-- valuation.dcf
#check (ResearchCore.Thesis.discountedValue : ℚ → ℚ → ℚ → ℚ → ℚ → ℚ → ℚ → ℚ → ℚ)
-- valuation.spread
#check (ResearchCore.FinancialOntology.spread : ℚ → ℚ → ℚ)
-- valuation.terminal
#check (ResearchCore.CompanyRevisions.perpetuity : ℚ → ℚ → ℚ → Option ℚ)
-- valuation.discount
#check (ResearchCore.FinancialOntology.discount : ℚ → ℚ → ℚ)
-- valuation.prior_index
#check (ResearchCore.FinancialOntology.priorPV : ℚ → ℚ → ℚ → ℚ)
-- valuation.implied_book
#check (ResearchCore.FinancialOntology.bookProxy : ℚ → ℚ → ℚ)
-- market.proxy_shares
#check (ResearchCore.FinancialOntology.shareProxy : ℚ → ℚ → ℚ)
-- market.split
#check (ResearchCore.FinancialOntology.preSplit : ℚ → ℚ → ℚ)
-- market.target_change
#check (ResearchCore.Finance.growthPercent : ℚ → ℚ → ℚ)
-- rating.total_return
#check (ResearchCore.InvestmentChain.totalReturn : ℚ → ℚ → ℚ → ℚ)
-- rating.barrier
#check (ResearchCore.FinancialOntology.hurdle : ℚ → ℚ → ℚ)
-- rating.gap
#check (ResearchCore.FinancialOntology.ratingGap : ℚ → ℚ → ℚ → ℚ → ℚ)
-- rating.lower_buy
#check (ResearchCore.FinancialOntology.lowerBuy : ℚ → ℚ → ℚ → ℚ → Bool)
-- math.delta
#check (ResearchCore.FinancialOntology.delta : ℚ → ℚ → ℚ)
-- math.ratio
#check (ResearchCore.FinancialOntology.ratio : ℚ → ℚ → ℚ)
-- math.fraction
#check (ResearchCore.FinancialOntology.fraction : ℚ → ℚ)
-- math.complement
#check (ResearchCore.FinancialOntology.complement : ℚ → ℚ)
-- math.scale
#check (ResearchCore.FinancialOntology.scale : ℚ → ℚ → ℚ)
-- math.base
#check (ResearchCore.FinancialOntology.base : ℚ → ℚ)
-- unit.usdb_to_usdm
#check (ResearchCore.FinancialOntology.scaleBillion : ℚ → ℚ)
-- logic.and
#check (ResearchCore.FinDSL.both : FinDSL.Status → FinDSL.Status → FinDSL.Status)
-- logic.or
#check (ResearchCore.FinDSL.either : FinDSL.Status → FinDSL.Status → FinDSL.Status)
-- logic.evaluate
#check (ResearchCore.FinDSL.evaluate : (Nat → FinDSL.Status) → FinDSL.Rule → FinDSL.Status)
-- logic.forced
#check (ResearchCore.SourceAudit.Forced : (ℚ → Prop) → (ℚ → Prop) → Prop)
-- logic.underdetermined
#check (ResearchCore.SourceAudit.OpenQuestion : (ℚ → Prop) → (ℚ → Prop) → Prop)
-- logic.contradiction
#check (ResearchCore.SourceAudit.MinimalConflict : SourceAudit.Cells → Prop)
-- accounting.growth dbs-may/revenue.2024, dbs-may/revenue.2025
example : ResearchCore.Finance.growthPercent (60922/1 : ℚ) (130497/1 : ℚ) = (3478750/30461 : ℚ) := by decide +kernel
-- accounting.growth dbs-may/revenue.2025, dbs-may/revenue.2026
example : ResearchCore.Finance.growthPercent (130497/1 : ℚ) (215938/1 : ℚ) = (8544100/130497 : ℚ) := by decide +kernel
-- accounting.growth dbs-may/revenue.2026, dbs-may/revenue.2027
example : ResearchCore.Finance.growthPercent (215938/1 : ℚ) (392144/1 : ℚ) = (8810300/107969 : ℚ) := by decide +kernel
-- accounting.growth dbs-may/gross_profit.2024, dbs-may/gross_profit.2025
example : ResearchCore.Finance.growthPercent (44958/1 : ℚ) (98505/1 : ℚ) = (892450/7493 : ℚ) := by decide +kernel
-- accounting.growth dbs-may/gross_profit.2025, dbs-may/gross_profit.2026
example : ResearchCore.Finance.growthPercent (98505/1 : ℚ) (153994/1 : ℚ) = (1109780/19701 : ℚ) := by decide +kernel
-- accounting.growth dbs-may/gross_profit.2026, dbs-may/gross_profit.2027
example : ResearchCore.Finance.growthPercent (153994/1 : ℚ) (294571/1 : ℚ) = (7028850/76997 : ℚ) := by decide +kernel
-- accounting.growth dbs-may/ebitda.2024, dbs-may/ebitda.2025
example : ResearchCore.Finance.growthPercent (38642/1 : ℚ) (88652/1 : ℚ) = (2500500/19321 : ℚ) := by decide +kernel
-- accounting.growth dbs-may/ebitda.2025, dbs-may/ebitda.2026
example : ResearchCore.Finance.growthPercent (88652/1 : ℚ) (140141/1 : ℚ) = (1287225/22163 : ℚ) := by decide +kernel
-- accounting.growth dbs-may/ebitda.2026, dbs-may/ebitda.2027
example : ResearchCore.Finance.growthPercent (140141/1 : ℚ) (263636/1 : ℚ) = (12349500/140141 : ℚ) := by decide +kernel
-- accounting.growth dbs-may/net_profit.2024, dbs-may/net_profit.2025
example : ResearchCore.Finance.growthPercent (32312/1 : ℚ) (74266/1 : ℚ) = (524425/4039 : ℚ) := by decide +kernel
-- accounting.growth dbs-may/net_profit.2025, dbs-may/net_profit.2026
example : ResearchCore.Finance.growthPercent (74266/1 : ℚ) (116996/1 : ℚ) = (2136500/37133 : ℚ) := by decide +kernel
-- accounting.growth dbs-may/net_profit.2026, dbs-may/net_profit.2027
example : ResearchCore.Finance.growthPercent (116996/1 : ℚ) (217170/1 : ℚ) = (2504350/29249 : ℚ) := by decide +kernel
-- accounting.growth dbs-may/fcf.2024, dbs-may/fcf.2025
example : ResearchCore.Finance.growthPercent (27021/1 : ℚ) (60853/1 : ℚ) = (3383200/27021 : ℚ) := by decide +kernel
-- accounting.growth dbs-may/fcf.2025, dbs-may/fcf.2026
example : ResearchCore.Finance.growthPercent (60853/1 : ℚ) (96677/1 : ℚ) = (3582400/60853 : ℚ) := by decide +kernel
-- accounting.growth dbs-may/fcf.2026, dbs-may/fcf.2027
example : ResearchCore.Finance.growthPercent (96677/1 : ℚ) (197713/1 : ℚ) = (10103600/96677 : ℚ) := by decide +kernel
-- accounting.growth dbs-may/capex.2024, dbs-may/capex.2025
example : ResearchCore.Finance.growthPercent (1068/1 : ℚ) (3236/1 : ℚ) = (54200/267 : ℚ) := by decide +kernel
-- accounting.growth dbs-may/capex.2025, dbs-may/capex.2026
example : ResearchCore.Finance.growthPercent (3236/1 : ℚ) (6042/1 : ℚ) = (70150/809 : ℚ) := by decide +kernel
-- accounting.growth dbs-may/capex.2026, dbs-may/capex.2027
example : ResearchCore.Finance.growthPercent (6042/1 : ℚ) (8391/1 : ℚ) = (39150/1007 : ℚ) := by decide +kernel
-- accounting.margin dbs-may/net_profit.2024, dbs-may/revenue.2024
example : ResearchCore.FinancialOntology.marginRate (32312/1 : ℚ) (60922/1 : ℚ) = (1615600/30461 : ℚ) := by decide +kernel
-- accounting.margin dbs-may/ebitda.2024, dbs-may/revenue.2024
example : ResearchCore.FinancialOntology.marginRate (38642/1 : ℚ) (60922/1 : ℚ) = (1932100/30461 : ℚ) := by decide +kernel
-- accounting.margin dbs-may/gross_profit.2024, dbs-may/revenue.2024
example : ResearchCore.FinancialOntology.marginRate (44958/1 : ℚ) (60922/1 : ℚ) = (2247900/30461 : ℚ) := by decide +kernel
-- accounting.margin dbs-may/net_profit.2025, dbs-may/revenue.2025
example : ResearchCore.FinancialOntology.marginRate (74266/1 : ℚ) (130497/1 : ℚ) = (7426600/130497 : ℚ) := by decide +kernel
-- accounting.margin dbs-may/ebitda.2025, dbs-may/revenue.2025
example : ResearchCore.FinancialOntology.marginRate (88652/1 : ℚ) (130497/1 : ℚ) = (8865200/130497 : ℚ) := by decide +kernel
-- accounting.margin dbs-may/gross_profit.2025, dbs-may/revenue.2025
example : ResearchCore.FinancialOntology.marginRate (98505/1 : ℚ) (130497/1 : ℚ) = (3283500/43499 : ℚ) := by decide +kernel
-- accounting.margin dbs-may/net_profit.2026, dbs-may/revenue.2026
example : ResearchCore.FinancialOntology.marginRate (116996/1 : ℚ) (215938/1 : ℚ) = (5849800/107969 : ℚ) := by decide +kernel
-- accounting.margin dbs-may/ebitda.2026, dbs-may/revenue.2026
example : ResearchCore.FinancialOntology.marginRate (140141/1 : ℚ) (215938/1 : ℚ) = (7007050/107969 : ℚ) := by decide +kernel
-- accounting.margin dbs-may/gross_profit.2026, dbs-may/revenue.2026
example : ResearchCore.FinancialOntology.marginRate (153994/1 : ℚ) (215938/1 : ℚ) = (7699700/107969 : ℚ) := by decide +kernel
-- accounting.margin dbs-may/net_profit.2027, dbs-may/revenue.2027
example : ResearchCore.FinancialOntology.marginRate (217170/1 : ℚ) (392144/1 : ℚ) = (2714625/49018 : ℚ) := by decide +kernel
-- accounting.margin dbs-may/ebitda.2027, dbs-may/revenue.2027
example : ResearchCore.FinancialOntology.marginRate (263636/1 : ℚ) (392144/1 : ℚ) = (1647725/24509 : ℚ) := by decide +kernel
-- accounting.margin dbs-may/gross_profit.2027, dbs-may/revenue.2027
example : ResearchCore.FinancialOntology.marginRate (294571/1 : ℚ) (392144/1 : ℚ) = (7364275/98036 : ℚ) := by decide +kernel
-- rating.barrier dbs-may/spot, dbs-may/large
example : ResearchCore.FinancialOntology.hurdle (21951/100 : ℚ) (10/1 : ℚ) = (241461/1000 : ℚ) := by decide +kernel
-- rating.barrier dbs-may/spot, dbs-may/small
example : ResearchCore.FinancialOntology.hurdle (21951/100 : ℚ) (15/1 : ℚ) = (504873/2000 : ℚ) := by decide +kernel
-- market.proxy_shares dbs-may/capital, dbs-may/spot
example : ResearchCore.FinancialOntology.shareProxy (53121/10 : ℚ) (21951/100 : ℚ) = (177070000/7317 : ℚ) := by decide +kernel
-- unit.usdb_to_usdm dbs-may/capital
example : ResearchCore.FinancialOntology.scaleBillion (53121/10 : ℚ) = (5312100/1 : ℚ) := by decide +kernel
-- valuation.implied_book dbs-may/spot, dbs-may/bookSnapshot
example : ResearchCore.FinancialOntology.bookProxy (21951/100 : ℚ) (136/5 : ℚ) = (21951/2720 : ℚ) := by decide +kernel
-- accounting.growth dbs-nov/revenue.2024, dbs-nov/revenue.2025
example : ResearchCore.Finance.growthPercent (60922/1 : ℚ) (130497/1 : ℚ) = (3478750/30461 : ℚ) := by decide +kernel
-- accounting.growth dbs-nov/revenue.2025, dbs-nov/revenue.2026
example : ResearchCore.Finance.growthPercent (130497/1 : ℚ) (215938/1 : ℚ) = (8544100/130497 : ℚ) := by decide +kernel
-- accounting.growth dbs-nov/revenue.2026, dbs-nov/revenue.2027
example : ResearchCore.Finance.growthPercent (215938/1 : ℚ) (424153/1 : ℚ) = (10410750/107969 : ℚ) := by decide +kernel
-- accounting.growth dbs-nov/revenue.2027, dbs-nov/revenue.2028
example : ResearchCore.Finance.growthPercent (424153/1 : ℚ) (733933/1 : ℚ) = (30978000/424153 : ℚ) := by decide +kernel
-- accounting.growth dbs-nov/gross_profit.2024, dbs-nov/gross_profit.2025
example : ResearchCore.Finance.growthPercent (44958/1 : ℚ) (98505/1 : ℚ) = (892450/7493 : ℚ) := by decide +kernel
-- accounting.growth dbs-nov/gross_profit.2025, dbs-nov/gross_profit.2026
example : ResearchCore.Finance.growthPercent (98505/1 : ℚ) (153994/1 : ℚ) = (1109780/19701 : ℚ) := by decide +kernel
-- accounting.growth dbs-nov/gross_profit.2026, dbs-nov/gross_profit.2027
example : ResearchCore.Finance.growthPercent (153994/1 : ℚ) (313347/1 : ℚ) = (7967650/76997 : ℚ) := by decide +kernel
-- accounting.growth dbs-nov/gross_profit.2027, dbs-nov/gross_profit.2028
example : ResearchCore.Finance.growthPercent (313347/1 : ℚ) (530365/1 : ℚ) = (21701800/313347 : ℚ) := by decide +kernel
-- accounting.growth dbs-nov/ebitda.2024, dbs-nov/ebitda.2025
example : ResearchCore.Finance.growthPercent (38642/1 : ℚ) (88652/1 : ℚ) = (2500500/19321 : ℚ) := by decide +kernel
-- accounting.growth dbs-nov/ebitda.2025, dbs-nov/ebitda.2026
example : ResearchCore.Finance.growthPercent (88652/1 : ℚ) (140142/1 : ℚ) = (1287250/22163 : ℚ) := by decide +kernel
-- accounting.growth dbs-nov/ebitda.2026, dbs-nov/ebitda.2027
example : ResearchCore.Finance.growthPercent (140142/1 : ℚ) (281840/1 : ℚ) = (7084900/70071 : ℚ) := by decide +kernel
-- accounting.growth dbs-nov/ebitda.2027, dbs-nov/ebitda.2028
example : ResearchCore.Finance.growthPercent (281840/1 : ℚ) (478562/1 : ℚ) = (491805/7046 : ℚ) := by decide +kernel
-- accounting.growth dbs-nov/net_profit.2024, dbs-nov/net_profit.2025
example : ResearchCore.Finance.growthPercent (32312/1 : ℚ) (74266/1 : ℚ) = (524425/4039 : ℚ) := by decide +kernel
-- accounting.growth dbs-nov/net_profit.2025, dbs-nov/net_profit.2026
example : ResearchCore.Finance.growthPercent (74266/1 : ℚ) (116996/1 : ℚ) = (2136500/37133 : ℚ) := by decide +kernel
-- accounting.growth dbs-nov/net_profit.2026, dbs-nov/net_profit.2027
example : ResearchCore.Finance.growthPercent (116996/1 : ℚ) (233714/1 : ℚ) = (2917950/29249 : ℚ) := by decide +kernel
-- accounting.growth dbs-nov/net_profit.2027, dbs-nov/net_profit.2028
example : ResearchCore.Finance.growthPercent (233714/1 : ℚ) (397591/1 : ℚ) = (8193850/116857 : ℚ) := by decide +kernel
-- accounting.growth dbs-nov/fcf.2024, dbs-nov/fcf.2025
example : ResearchCore.Finance.growthPercent (27023/1 : ℚ) (60855/1 : ℚ) = (3383200/27023 : ℚ) := by decide +kernel
-- accounting.growth dbs-nov/fcf.2025, dbs-nov/fcf.2026
example : ResearchCore.Finance.growthPercent (60855/1 : ℚ) (96677/1 : ℚ) = (716440/12171 : ℚ) := by decide +kernel
-- accounting.growth dbs-nov/fcf.2026, dbs-nov/fcf.2027
example : ResearchCore.Finance.growthPercent (96677/1 : ℚ) (181115/1 : ℚ) = (8443800/96677 : ℚ) := by decide +kernel
-- accounting.growth dbs-nov/fcf.2027, dbs-nov/fcf.2028
example : ResearchCore.Finance.growthPercent (181115/1 : ℚ) (342345/1 : ℚ) = (3224600/36223 : ℚ) := by decide +kernel
-- accounting.growth dbs-nov/capex.2024, dbs-nov/capex.2025
example : ResearchCore.Finance.growthPercent (1069/1 : ℚ) (3236/1 : ℚ) = (216700/1069 : ℚ) := by decide +kernel
-- accounting.growth dbs-nov/capex.2025, dbs-nov/capex.2026
example : ResearchCore.Finance.growthPercent (3236/1 : ℚ) (6042/1 : ℚ) = (70150/809 : ℚ) := by decide +kernel
-- accounting.growth dbs-nov/capex.2026, dbs-nov/capex.2027
example : ResearchCore.Finance.growthPercent (6042/1 : ℚ) (12285/1 : ℚ) = (104050/1007 : ℚ) := by decide +kernel
-- accounting.growth dbs-nov/capex.2027, dbs-nov/capex.2028
example : ResearchCore.Finance.growthPercent (12285/1 : ℚ) (15805/1 : ℚ) = (70400/2457 : ℚ) := by decide +kernel
-- accounting.margin dbs-nov/net_profit.2024, dbs-nov/revenue.2024
example : ResearchCore.FinancialOntology.marginRate (32312/1 : ℚ) (60922/1 : ℚ) = (1615600/30461 : ℚ) := by decide +kernel
-- accounting.margin dbs-nov/ebitda.2024, dbs-nov/revenue.2024
example : ResearchCore.FinancialOntology.marginRate (38642/1 : ℚ) (60922/1 : ℚ) = (1932100/30461 : ℚ) := by decide +kernel
-- accounting.margin dbs-nov/gross_profit.2024, dbs-nov/revenue.2024
example : ResearchCore.FinancialOntology.marginRate (44958/1 : ℚ) (60922/1 : ℚ) = (2247900/30461 : ℚ) := by decide +kernel
-- accounting.margin dbs-nov/net_profit.2025, dbs-nov/revenue.2025
example : ResearchCore.FinancialOntology.marginRate (74266/1 : ℚ) (130497/1 : ℚ) = (7426600/130497 : ℚ) := by decide +kernel
-- accounting.margin dbs-nov/ebitda.2025, dbs-nov/revenue.2025
example : ResearchCore.FinancialOntology.marginRate (88652/1 : ℚ) (130497/1 : ℚ) = (8865200/130497 : ℚ) := by decide +kernel
-- accounting.margin dbs-nov/gross_profit.2025, dbs-nov/revenue.2025
example : ResearchCore.FinancialOntology.marginRate (98505/1 : ℚ) (130497/1 : ℚ) = (3283500/43499 : ℚ) := by decide +kernel
-- accounting.margin dbs-nov/net_profit.2026, dbs-nov/revenue.2026
example : ResearchCore.FinancialOntology.marginRate (116996/1 : ℚ) (215938/1 : ℚ) = (5849800/107969 : ℚ) := by decide +kernel
-- accounting.margin dbs-nov/ebitda.2026, dbs-nov/revenue.2026
example : ResearchCore.FinancialOntology.marginRate (140142/1 : ℚ) (215938/1 : ℚ) = (7007100/107969 : ℚ) := by decide +kernel
-- accounting.margin dbs-nov/gross_profit.2026, dbs-nov/revenue.2026
example : ResearchCore.FinancialOntology.marginRate (153994/1 : ℚ) (215938/1 : ℚ) = (7699700/107969 : ℚ) := by decide +kernel
-- accounting.margin dbs-nov/net_profit.2027, dbs-nov/revenue.2027
example : ResearchCore.FinancialOntology.marginRate (233714/1 : ℚ) (424153/1 : ℚ) = (23371400/424153 : ℚ) := by decide +kernel
-- accounting.margin dbs-nov/ebitda.2027, dbs-nov/revenue.2027
example : ResearchCore.FinancialOntology.marginRate (281840/1 : ℚ) (424153/1 : ℚ) = (28184000/424153 : ℚ) := by decide +kernel
-- accounting.margin dbs-nov/gross_profit.2027, dbs-nov/revenue.2027
example : ResearchCore.FinancialOntology.marginRate (313347/1 : ℚ) (424153/1 : ℚ) = (31334700/424153 : ℚ) := by decide +kernel
-- accounting.margin dbs-nov/net_profit.2028, dbs-nov/revenue.2028
example : ResearchCore.FinancialOntology.marginRate (397591/1 : ℚ) (733933/1 : ℚ) = (39759100/733933 : ℚ) := by decide +kernel
-- accounting.margin dbs-nov/ebitda.2028, dbs-nov/revenue.2028
example : ResearchCore.FinancialOntology.marginRate (478562/1 : ℚ) (733933/1 : ℚ) = (47856200/733933 : ℚ) := by decide +kernel
-- accounting.margin dbs-nov/gross_profit.2028, dbs-nov/revenue.2028
example : ResearchCore.FinancialOntology.marginRate (530365/1 : ℚ) (733933/1 : ℚ) = (53036500/733933 : ℚ) := by decide +kernel
-- rating.barrier dbs-nov/spot, dbs-nov/large
example : ResearchCore.FinancialOntology.hurdle (12553/100 : ℚ) (10/1 : ℚ) = (138083/1000 : ℚ) := by decide +kernel
-- rating.barrier dbs-nov/spot, dbs-nov/small
example : ResearchCore.FinancialOntology.hurdle (12553/100 : ℚ) (15/1 : ℚ) = (288719/2000 : ℚ) := by decide +kernel
-- market.proxy_shares dbs-nov/capital, dbs-nov/spot
example : ResearchCore.FinancialOntology.shareProxy (303117/100 : ℚ) (12553/100 : ℚ) = (303117000/12553 : ℚ) := by decide +kernel
-- unit.usdb_to_usdm dbs-nov/capital
example : ResearchCore.FinancialOntology.scaleBillion (303117/100 : ℚ) = (3031170/1 : ℚ) := by decide +kernel
-- valuation.implied_book dbs-nov/spot, dbs-nov/bookSnapshot
example : ResearchCore.FinancialOntology.bookProxy (12553/100 : ℚ) (489/25 : ℚ) = (12553/1956 : ℚ) := by decide +kernel
-- market.target_change psr-0ce9c438973e/oldTarget, psr-0ce9c438973e/target
example : ResearchCore.Finance.growthPercent (155/1 : ℚ) (160/1 : ℚ) = (100/31 : ℚ) := by decide +kernel
-- valuation.spread psr-0ce9c438973e/wacc, psr-0ce9c438973e/growth
example : ResearchCore.FinancialOntology.spread (34/5 : ℚ) (9/2 : ℚ) = (23/10 : ℚ) := by decide +kernel
-- forecast.margin_factor psr-0ce9c438973e/salesDelta, psr-0ce9c438973e/profitDelta
example : ResearchCore.CompanyRevisions.marginFactor (5/1 : ℚ) (7/1 : ℚ) = (107/105 : ℚ) := by decide +kernel
-- market.target_change roll-forward/oldTarget, roll-forward/target
example : ResearchCore.Finance.growthPercent (200/1 : ℚ) (220/1 : ℚ) = (10/1 : ℚ) := by decide +kernel
-- valuation.spread roll-forward/wacc, roll-forward/growth
example : ResearchCore.FinancialOntology.spread (15/2 : ℚ) (21/5 : ℚ) = (33/10 : ℚ) := by decide +kernel
-- forecast.margin_factor roll-forward/salesDelta, roll-forward/profitDelta
example : ResearchCore.CompanyRevisions.marginFactor (12/1 : ℚ) (4/1 : ℚ) = (13/14 : ℚ) := by decide +kernel
-- valuation.discount roll-forward/pe, roll-forward/peers
example : ResearchCore.FinancialOntology.discount (24/1 : ℚ) (28/1 : ℚ) = (100/7 : ℚ) := by decide +kernel
-- market.target_change psr-2738337cf82a/oldTarget, psr-2738337cf82a/target
example : ResearchCore.Finance.growthPercent (285/1 : ℚ) (300/1 : ℚ) = (100/19 : ℚ) := by decide +kernel
-- forecast.margin_factor psr-2738337cf82a/salesDelta, psr-2738337cf82a/profitDelta
example : ResearchCore.CompanyRevisions.marginFactor (11/1 : ℚ) (11/1 : ℚ) = (1/1 : ℚ) := by decide +kernel
-- market.target_change psr-42f13d8c52a6/oldTarget, psr-42f13d8c52a6/target
example : ResearchCore.Finance.growthPercent (140/1 : ℚ) (155/1 : ℚ) = (75/7 : ℚ) := by decide +kernel
-- valuation.spread psr-42f13d8c52a6/wacc, psr-42f13d8c52a6/growth
example : ResearchCore.FinancialOntology.spread (34/5 : ℚ) (9/2 : ℚ) = (23/10 : ℚ) := by decide +kernel
-- market.target_change inventory/oldTarget, inventory/target
example : ResearchCore.Finance.growthPercent (130/1 : ℚ) (145/1 : ℚ) = (150/13 : ℚ) := by decide +kernel
-- market.target_change ai-guidance/oldTarget, ai-guidance/target
example : ResearchCore.Finance.growthPercent (315/1 : ℚ) (440/1 : ℚ) = (2500/63 : ℚ) := by decide +kernel
-- valuation.spread ai-guidance/wacc, ai-guidance/growth
example : ResearchCore.FinancialOntology.spread (34/5 : ℚ) (9/2 : ℚ) = (23/10 : ℚ) := by decide +kernel
-- forecast.margin_factor ai-guidance/salesDelta, ai-guidance/profitDelta
example : ResearchCore.CompanyRevisions.marginFactor (30/1 : ℚ) (52/1 : ℚ) = (76/65 : ℚ) := by decide +kernel
-- market.target_change psr-66e204c2ef4c/oldTarget, psr-66e204c2ef4c/target
example : ResearchCore.Finance.growthPercent (300/1 : ℚ) (225/1 : ℚ) = (-25/1 : ℚ) := by decide +kernel
-- market.target_change psr-833ec09ca83b/oldTarget, psr-833ec09ca83b/target
example : ResearchCore.Finance.growthPercent (685/1 : ℚ) (970/1 : ℚ) = (5700/137 : ℚ) := by decide +kernel
-- valuation.spread psr-833ec09ca83b/wacc, psr-833ec09ca83b/growth
example : ResearchCore.FinancialOntology.spread (34/5 : ℚ) (9/2 : ℚ) = (23/10 : ℚ) := by decide +kernel
-- forecast.margin_factor psr-833ec09ca83b/salesDelta, psr-833ec09ca83b/profitDelta
example : ResearchCore.CompanyRevisions.marginFactor (29/1 : ℚ) (35/1 : ℚ) = (45/43 : ℚ) := by decide +kernel
-- market.target_change psr-97a098b2da17/oldTarget, psr-97a098b2da17/target
example : ResearchCore.Finance.growthPercent (185/1 : ℚ) (200/1 : ℚ) = (300/37 : ℚ) := by decide +kernel
-- forecast.margin_factor psr-97a098b2da17/salesDelta, psr-97a098b2da17/profitDelta
example : ResearchCore.CompanyRevisions.marginFactor (4/1 : ℚ) (10/1 : ℚ) = (55/52 : ℚ) := by decide +kernel
-- market.target_change psr-9ed0841615d9/oldTarget, psr-9ed0841615d9/target
example : ResearchCore.Finance.growthPercent (970/1 : ℚ) (1400/1 : ℚ) = (4300/97 : ℚ) := by decide +kernel
-- valuation.spread psr-9ed0841615d9/wacc, psr-9ed0841615d9/growth
example : ResearchCore.FinancialOntology.spread (34/5 : ℚ) (9/2 : ℚ) = (23/10 : ℚ) := by decide +kernel
-- valuation.spread psr-9f3c11be892d/wacc, psr-9f3c11be892d/growth
example : ResearchCore.FinancialOntology.spread (34/5 : ℚ) (9/2 : ℚ) = (23/10 : ℚ) := by decide +kernel
-- market.target_change psr-a403d3c6e067/oldTarget, psr-a403d3c6e067/target
example : ResearchCore.Finance.growthPercent (145/1 : ℚ) (185/1 : ℚ) = (800/29 : ℚ) := by decide +kernel
-- forecast.margin_factor psr-a403d3c6e067/salesDelta, psr-a403d3c6e067/profitDelta
example : ResearchCore.CompanyRevisions.marginFactor (24/1 : ℚ) (31/1 : ℚ) = (131/124 : ℚ) := by decide +kernel
-- market.target_change psr-a62f0a57fc24/oldTarget, psr-a62f0a57fc24/target
example : ResearchCore.Finance.growthPercent (645/1 : ℚ) (685/1 : ℚ) = (800/129 : ℚ) := by decide +kernel
-- valuation.spread psr-a62f0a57fc24/wacc, psr-a62f0a57fc24/growth
example : ResearchCore.FinancialOntology.spread (34/5 : ℚ) (9/2 : ℚ) = (23/10 : ℚ) := by decide +kernel
-- forecast.margin_factor psr-a62f0a57fc24/salesDelta, psr-a62f0a57fc24/profitDelta
example : ResearchCore.CompanyRevisions.marginFactor (13/1 : ℚ) (27/1 : ℚ) = (127/113 : ℚ) := by decide +kernel
-- market.target_change blackwell/oldTarget, blackwell/target
example : ResearchCore.Finance.growthPercent (160/1 : ℚ) (130/1 : ℚ) = (-75/4 : ℚ) := by decide +kernel
-- forecast.margin_factor blackwell/salesDelta, blackwell/profitDelta
example : ResearchCore.CompanyRevisions.marginFactor (5/1 : ℚ) (-3/1 : ℚ) = (97/105 : ℚ) := by decide +kernel
-- market.target_change psr-a678231475c6/oldTarget, psr-a678231475c6/target
example : ResearchCore.Finance.growthPercent (220/1 : ℚ) (285/1 : ℚ) = (325/11 : ℚ) := by decide +kernel
-- forecast.margin_factor psr-a678231475c6/salesDelta, psr-a678231475c6/profitDelta
example : ResearchCore.CompanyRevisions.marginFactor (11/1 : ℚ) (17/1 : ℚ) = (39/37 : ℚ) := by decide +kernel
-- market.target_change psr-ef67454c35cd/oldTarget, psr-ef67454c35cd/target
example : ResearchCore.Finance.growthPercent (440/1 : ℚ) (645/1 : ℚ) = (1025/22 : ℚ) := by decide +kernel
-- valuation.spread psr-ef67454c35cd/wacc, psr-ef67454c35cd/growth
example : ResearchCore.FinancialOntology.spread (34/5 : ℚ) (9/2 : ℚ) = (23/10 : ℚ) := by decide +kernel
-- forecast.margin_factor psr-ef67454c35cd/salesDelta, psr-ef67454c35cd/profitDelta
example : ResearchCore.CompanyRevisions.marginFactor (35/1 : ℚ) (69/1 : ℚ) = (169/135 : ℚ) := by decide +kernel
