module
public import ResearchCore.FinDSL
public import ReportModels.ThesisBatch
@[expose] public section
set_option autoImplicit false
set_option maxHeartbeats 2000000
namespace ReportModels.FinPrograms
open ResearchCore.Thesis ResearchCore.FinDSL

-- aa61c7e85ce6e2a5b1aa539f9c33b4b82b0eebe9f42f3543436f79bf65974f81
open ReportModels.NVDAInvestment in
def NovemberPE (p : Point) : Report :=
  ⟨⟨⟨src_revenue27, src_profit27, (src_revenue27*src_managementGrowth/100), (src_revenue28-src_revenue27), p.x1, p.x2, p.x3, (1-((src_profit28-src_profit27)/(src_revenue28-src_revenue27))), p.x4, (0 : ℚ), (0 : ℚ), (0 : ℚ)⟩, ((src_profit28-src_fcf28)-src_capex28), src_capex28, .earnings src_profit27 (1/12 : ℚ) ((src_marketCap*1000/src_price)*p.x6) p.x5, (src_price*(1+src_largeThreshold/100))⟩, some ⟨src_price, (0 : ℚ), src_largeThreshold, none⟩, .scenario, 20261120⟩
def NovemberPE_orders : Rule := (.alternative (.require (.fact 0) (.require (.fact 24) (.require (.fact 25) (.require (.fact 26) (.require (.fact 27) (.fact 28)))))) (.fact 29))
def NovemberPE_supplyGate : Rule := (.require (.fact 30) (.fact 31))
def NovemberPE_delivery : Rule := (.require (.alternative (.require (.fact 0) (.require (.fact 24) (.require (.fact 25) (.require (.fact 26) (.require (.fact 27) (.fact 28)))))) (.fact 29)) (.require (.fact 30) (.fact 31)))
def NovemberPE_sales : Rule := (.require (.fact 22) (.require (.fact 14) (.require (.fact 23) (.require (.require (.alternative (.require (.fact 0) (.require (.fact 24) (.require (.fact 25) (.require (.fact 26) (.require (.fact 27) (.fact 28)))))) (.fact 29)) (.require (.fact 30) (.fact 31))) (.fact 32)))))
def NovemberPE_marginFromCosts : Rule := (.require (.fact 32) (.fact 38))
def NovemberPE_profit : Rule := (.require (.require (.fact 22) (.require (.fact 14) (.require (.fact 23) (.require (.require (.alternative (.require (.fact 0) (.require (.fact 24) (.require (.fact 25) (.require (.fact 26) (.require (.fact 27) (.fact 28)))))) (.fact 29)) (.require (.fact 30) (.fact 31))) (.fact 32))))) (.require (.fact 13) (.fact 33)))
def NovemberPE_freeCash : Rule := (.require (.require (.require (.fact 22) (.require (.fact 14) (.require (.fact 23) (.require (.require (.alternative (.require (.fact 0) (.require (.fact 24) (.require (.fact 25) (.require (.fact 26) (.require (.fact 27) (.fact 28)))))) (.fact 29)) (.require (.fact 30) (.fact 31))) (.fact 32))))) (.require (.fact 13) (.fact 33))) (.fact 39))
def NovemberPE_cy : Rule := (.require (.require (.require (.fact 22) (.require (.fact 14) (.require (.fact 23) (.require (.require (.alternative (.require (.fact 0) (.require (.fact 24) (.require (.fact 25) (.require (.fact 26) (.require (.fact 27) (.fact 28)))))) (.fact 29)) (.require (.fact 30) (.fact 31))) (.fact 32))))) (.require (.fact 13) (.fact 33))) (.require (.fact 34) (.fact 35)))
def NovemberPE_sustainPE : Rule := (.fact 37)
def NovemberPE_operatingBuy : Rule := (.require (.require (.require (.require (.fact 22) (.require (.fact 14) (.require (.fact 23) (.require (.require (.alternative (.require (.fact 0) (.require (.fact 24) (.require (.fact 25) (.require (.fact 26) (.require (.fact 27) (.fact 28)))))) (.fact 29)) (.require (.fact 30) (.fact 31))) (.fact 32))))) (.require (.fact 13) (.fact 33))) (.require (.fact 34) (.fact 35))) (.require (.fact 15) (.require (.fact 16) (.fact 17))))
def NovemberPE_buy : Rule := (.alternative (.require (.require (.require (.require (.fact 22) (.require (.fact 14) (.require (.fact 23) (.require (.require (.alternative (.require (.fact 0) (.require (.fact 24) (.require (.fact 25) (.require (.fact 26) (.require (.fact 27) (.fact 28)))))) (.fact 29)) (.require (.fact 30) (.fact 31))) (.fact 32))))) (.require (.fact 13) (.fact 33))) (.require (.fact 34) (.fact 35))) (.require (.fact 15) (.require (.fact 16) (.fact 17)))) (.require (.fact 36) (.require (.fact 18) (.require (.fact 15) (.require (.fact 16) (.fact 17))))))
theorem NovemberPE_bindings : ReportModels.NVDAInvestment.src_capex28 = (15805 : ℚ) ∧ ReportModels.NVDAInvestment.src_fcf28 = (342345 : ℚ) ∧ ReportModels.NVDAInvestment.src_largeThreshold = (10 : ℚ) ∧ ReportModels.NVDAInvestment.src_managementGrowth = (75 : ℚ) ∧ ReportModels.NVDAInvestment.src_marketCap = (303117 / 100 : ℚ) ∧ ReportModels.NVDAInvestment.src_price = (12553 / 100 : ℚ) ∧ ReportModels.NVDAInvestment.src_profit27 = (233714 : ℚ) ∧ ReportModels.NVDAInvestment.src_profit28 = (397591 : ℚ) ∧ ReportModels.NVDAInvestment.src_revenue27 = (424153 : ℚ) ∧ ReportModels.NVDAInvestment.src_revenue28 = (733933 : ℚ) := by decide +kernel
def NovemberPE_locked (p : Point) := NovemberPE {p with x5 := ReportModels.NVDAInvestment.src_multiple}
theorem NovemberPE_refines (p : Point) : (NovemberPE p).model = ReportModels.Thesis.NovemberPE.make p := by rfl

-- 45c24f501aad0d4db812470e0cc1f052ce691e7ea4b89f95b05e8a9864602abd
open ReportModels.DBSMayPB in
def MayBook (p : Point) : Report :=
  ⟨⟨⟨src_salesBase, (src_salesBase*(src_margin/100)), (src_salesBase*src_growth/100), ((src_salesBase*src_growth/100)*p.x2), p.x1, (1 : ℚ), p.x3, (1-(src_margin/100)), p.x4, (0 : ℚ), (0 : ℚ), (0 : ℚ)⟩, (0 : ℚ), (0 : ℚ), .book (src_quote/src_openingPB) src_dps p.x5 (src_marketCap*1000/src_quote) p.x6, ((src_quote*(1+src_large/100))-src_dps)⟩, some ⟨src_quote, src_dps, src_large, none⟩, .scenario, 20260525⟩
def MayBook_ops : Rule := (.require (.fact 5) (.require (.fact 6) (.require (.fact 7) (.fact 8))))
def MayBook_earnings : Rule := (.alternative (.require (.fact 5) (.require (.fact 6) (.require (.fact 7) (.fact 8)))) (.fact 9))
def MayBook_valuation : Rule := (.alternative (.require (.alternative (.require (.fact 5) (.require (.fact 6) (.require (.fact 7) (.fact 8)))) (.fact 9)) (.require (.fact 10) (.require (.fact 11) (.fact 2)))) (.require (.fact 11) (.require (.fact 13) (.fact 2))))
def MayBook_ratingCheck : Rule := (.require (.alternative (.require (.alternative (.require (.fact 5) (.require (.fact 6) (.require (.fact 7) (.fact 8)))) (.fact 9)) (.require (.fact 10) (.require (.fact 11) (.fact 2)))) (.require (.fact 11) (.require (.fact 13) (.fact 2)))) (.require (.fact 3) (.require (.fact 1) (.require (.fact 4) (.require (.fact 0) (.fact 12))))))
theorem MayBook_bindings : ReportModels.DBSMayPB.src_dps = (7 / 10 : ℚ) ∧ ReportModels.DBSMayPB.src_growth = (406 / 5 : ℚ) ∧ ReportModels.DBSMayPB.src_large = (10 : ℚ) ∧ ReportModels.DBSMayPB.src_margin = (553 / 10 : ℚ) ∧ ReportModels.DBSMayPB.src_marketCap = (53121 / 10 : ℚ) ∧ ReportModels.DBSMayPB.src_openingPB = (168 / 5 : ℚ) ∧ ReportModels.DBSMayPB.src_quote = (21951 / 100 : ℚ) ∧ ReportModels.DBSMayPB.src_salesBase = (215938 : ℚ) := by decide +kernel
def MayBook_locked (p : Point) := MayBook {p with x6 := ReportModels.DBSMayPB.src_peg}
theorem MayBook_refines (p : Point) : (MayBook p).model = ReportModels.Thesis.MayBook.make p := by rfl

-- d1673cba5571adebe070c76a4a11e1769aeeb6f62fbc9d1d7dd20f605b07ed83
open ReportModels.PhillipGuidance in
def Guidance (p : Point) : Report :=
  ⟨⟨⟨(100 : ℚ), (30 : ℚ), (((100 : ℚ))*src_salesDelta/100), (((100 : ℚ))*src_salesDelta/100), p.x1, (1 : ℚ), p.x2, (45/100 : ℚ), (0 : ℚ), p.x3, (0 : ℚ), (1/5 : ℚ)⟩, p.x4, (10 : ℚ), .discounted (src_wacc/100) (src_growth/100) (1 : ℚ) p.x6 (0 : ℚ) (0 : ℚ) (1 : ℚ), ((discountedValue (((30 : ℚ))-10) (src_wacc/100) (src_growth/100) 1 1 0 0 1)*p.x5)⟩, none, .comparison, 20230529⟩
def Guidance_ops : Rule := (.require (.fact 1) (.require (.fact 2) (.require (.fact 3) (.fact 4))))
def Guidance_earnings : Rule := (.alternative (.require (.fact 1) (.require (.fact 2) (.require (.fact 3) (.fact 4)))) (.fact 5))
def Guidance_valuation : Rule := (.require (.alternative (.require (.fact 1) (.require (.fact 2) (.require (.fact 3) (.fact 4)))) (.fact 5)) (.require (.fact 6) (.require (.fact 7) (.require (.fact 0) (.fact 8)))))
def Guidance_ratingCheck : Rule := (.require (.require (.alternative (.require (.fact 1) (.require (.fact 2) (.require (.fact 3) (.fact 4)))) (.fact 5)) (.require (.fact 6) (.require (.fact 7) (.require (.fact 0) (.fact 8))))) (.require (.fact 9) (.fact 10)))
theorem Guidance_bindings : ReportModels.PhillipGuidance.src_growth = (9 / 2 : ℚ) ∧ ReportModels.PhillipGuidance.src_salesDelta = (30 : ℚ) ∧ ReportModels.PhillipGuidance.src_wacc = (34 / 5 : ℚ) := by decide +kernel
theorem Guidance_refines (p : Point) : (Guidance p).model = ReportModels.Thesis.Guidance.make p := by rfl

-- a49ca9f3f362423dace211385a120842c5f3b6953f900ea138aaf2dad2c5f611
open ReportModels.PhillipRamp in
def Blackwell (p : Point) : Report :=
  ⟨⟨⟨(100 : ℚ), (40 : ℚ), (((100 : ℚ))*src_salesDelta/100), (((100 : ℚ))*src_salesDelta/100), (1 : ℚ), p.x1, p.x2, (1/2 : ℚ), p.x3, (0 : ℚ), (0 : ℚ), (1/5 : ℚ)⟩, p.x4, (10 : ℚ), .discounted (src_wacc/100) p.x5 (1 : ℚ) p.x6 (0 : ℚ) (0 : ℚ) (1 : ℚ), ((discountedValue (((40 : ℚ))-10) (src_oldWacc/100) p.x5 1 1 0 0 1)*(1 : ℚ))⟩, none, .comparison, 20250304⟩
def Blackwell_ops : Rule := (.require (.fact 1) (.require (.fact 2) (.require (.fact 3) (.fact 4))))
def Blackwell_earnings : Rule := (.alternative (.require (.fact 1) (.require (.fact 2) (.require (.fact 3) (.fact 4)))) (.fact 5))
def Blackwell_valuation : Rule := (.require (.alternative (.require (.fact 1) (.require (.fact 2) (.require (.fact 3) (.fact 4)))) (.fact 5)) (.require (.fact 6) (.require (.fact 7) (.require (.fact 0) (.fact 8)))))
def Blackwell_ratingCheck : Rule := (.require (.require (.alternative (.require (.fact 1) (.require (.fact 2) (.require (.fact 3) (.fact 4)))) (.fact 5)) (.require (.fact 6) (.require (.fact 7) (.require (.fact 0) (.fact 8))))) (.require (.fact 9) (.fact 10)))
theorem Blackwell_bindings : ReportModels.PhillipRamp.src_oldWacc = (34 / 5 : ℚ) ∧ ReportModels.PhillipRamp.src_salesDelta = (5 : ℚ) ∧ ReportModels.PhillipRamp.src_wacc = (79 / 10 : ℚ) := by decide +kernel
theorem Blackwell_refines (p : Point) : (Blackwell p).model = ReportModels.Thesis.Blackwell.make p := by rfl

-- 3c30ebc12ad80d15c5105442c448e3f7a10c1bc5cd9242c67b73eed7178e7d30
open ReportModels.PhillipInventory in
def Inventory (p : Point) : Report :=
  ⟨⟨⟨(200 : ℚ), (100 : ℚ), (((200 : ℚ))*src_salesDelta/100), (((200 : ℚ))*src_salesDelta/100), (1 : ℚ), (1 : ℚ), (1 : ℚ), (1/2 : ℚ), p.x6, (0 : ℚ), src_charge, p.x1⟩, p.x2, p.x3, .discounted (src_wacc/100) p.x4 (1 : ℚ) p.x5 (src_charge*p.x1) (0 : ℚ) (1 : ℚ), ((discountedValue (((100 : ℚ))-10) (src_oldWacc/100) p.x4 1 1 0 0 1)*(1 : ℚ))⟩, none, .comparison, 20250602⟩
def Inventory_ops : Rule := (.require (.fact 1) (.require (.fact 2) (.require (.fact 3) (.fact 4))))
def Inventory_earnings : Rule := (.alternative (.require (.fact 1) (.require (.fact 2) (.require (.fact 3) (.fact 4)))) (.fact 5))
def Inventory_valuation : Rule := (.require (.alternative (.require (.fact 1) (.require (.fact 2) (.require (.fact 3) (.fact 4)))) (.fact 5)) (.require (.fact 6) (.require (.fact 7) (.require (.fact 0) (.require (.fact 8) (.fact 11))))))
def Inventory_ratingCheck : Rule := (.require (.require (.alternative (.require (.fact 1) (.require (.fact 2) (.require (.fact 3) (.fact 4)))) (.fact 5)) (.require (.fact 6) (.require (.fact 7) (.require (.fact 0) (.require (.fact 8) (.fact 11)))))) (.require (.fact 9) (.fact 10)))
theorem Inventory_bindings : ReportModels.PhillipInventory.src_charge = (9 / 2 : ℚ) ∧ ReportModels.PhillipInventory.src_oldWacc = (79 / 10 : ℚ) ∧ ReportModels.PhillipInventory.src_salesDelta = (0 : ℚ) ∧ ReportModels.PhillipInventory.src_wacc = (15 / 2 : ℚ) := by decide +kernel
theorem Inventory_refines (p : Point) : (Inventory p).model = ReportModels.Thesis.Inventory.make p := by rfl

-- ff4c39f445b7288d5e71f16e396cfe1c15d51dc2f1fa6a8f44f78eec36eee9a0
open ReportModels.PhillipRoll in
def RollForward (p : Point) : Report :=
  ⟨⟨⟨(100 : ℚ), (40 : ℚ), (((100 : ℚ))*src_salesDelta/100), (((100 : ℚ))*src_salesDelta/100), p.x1, (1 : ℚ), p.x2, (1/2 : ℚ), p.x3, (0 : ℚ), (0 : ℚ), (1/5 : ℚ)⟩, p.x4, (10 : ℚ), .discounted (src_wacc/100) (src_growth/100) p.x5 p.x6 (0 : ℚ) (0 : ℚ) (1 : ℚ), ((discountedValue (((40 : ℚ))-10) (src_wacc/100) (src_oldGrowth/100) 1 1 0 0 1)*(1 : ℚ))⟩, none, .comparison, 20260302⟩
def RollForward_ops : Rule := (.require (.fact 1) (.require (.fact 2) (.require (.fact 3) (.fact 4))))
def RollForward_earnings : Rule := (.alternative (.require (.fact 1) (.require (.fact 2) (.require (.fact 3) (.fact 4)))) (.fact 5))
def RollForward_valuation : Rule := (.require (.alternative (.require (.fact 1) (.require (.fact 2) (.require (.fact 3) (.fact 4)))) (.fact 5)) (.require (.fact 6) (.require (.fact 7) (.require (.fact 0) (.require (.fact 8) (.fact 11))))))
def RollForward_ratingCheck : Rule := (.require (.require (.alternative (.require (.fact 1) (.require (.fact 2) (.require (.fact 3) (.fact 4)))) (.fact 5)) (.require (.fact 6) (.require (.fact 7) (.require (.fact 0) (.require (.fact 8) (.fact 11)))))) (.require (.fact 9) (.fact 10)))
theorem RollForward_bindings : ReportModels.PhillipRoll.src_growth = (21 / 5 : ℚ) ∧ ReportModels.PhillipRoll.src_oldGrowth = (9 / 2 : ℚ) ∧ ReportModels.PhillipRoll.src_salesDelta = (12 : ℚ) ∧ ReportModels.PhillipRoll.src_wacc = (15 / 2 : ℚ) := by decide +kernel
theorem RollForward_refines (p : Point) : (RollForward p).model = ReportModels.Thesis.RollForward.make p := by rfl
end ReportModels.FinPrograms
