import ReportModels.FinChecks
open ResearchCore.Thesis ResearchCore.FinDSL ReportModels.FinPrograms
def qstr (x : ℚ) := s!"{x.num}/{x.den}"
def flag : Status → String
  | .supported => "S"
  | .refuted => "R"
  | .unknown => "U"

def checkRows (name : String) (make : Point → Report) (xs : List Point) : IO Unit := do
  for p in xs do
    let r := make p
    let some a := run r.availableOn r | throw (IO.userError "invalid scenario")
    IO.println s!"F|{name}|{qstr a.delivered}|{qstr a.sales}|{qstr a.profit}|{qstr a.freeCash}|{qstr a.price}|{a.hurdlePass}|{flag a.numerical}|{flag (certified r.availableOn r .supported)}"

def checkGraph (key : String) (fixed atomCount : Nat) (expr : Rule) : IO Unit := do
  let mut results := ""
  for i in [:3+atomCount*3] do
    let atom (n : Nat) : Status :=
      if n < fixed then .supported else
      if i = 0 then .unknown else if i = 1 then .supported else if i = 2 then .refuted else
      if n-fixed = (i-3)/3 then
        match (i-3)%3 with
        | 0 => .refuted
        | 1 => .unknown
        | _ => .supported
      else if (i-3)%3 = 2 then .unknown else .supported
    let a := evaluate atom expr
    if a != evaluate atom (simplify expr) then throw (IO.userError "optimization mismatch")
    results := results ++ flag a
  IO.println s!"G|{key}|{results}"

#eval checkRows "NovemberPE" NovemberPE ReportModels.Thesis.NovemberPE.scenarios
#eval checkGraph "NovemberPE.orders" 22 18 NovemberPE_orders
#eval checkGraph "NovemberPE.supplyGate" 22 18 NovemberPE_supplyGate
#eval checkGraph "NovemberPE.delivery" 22 18 NovemberPE_delivery
#eval checkGraph "NovemberPE.sales" 22 18 NovemberPE_sales
#eval checkGraph "NovemberPE.marginFromCosts" 22 18 NovemberPE_marginFromCosts
#eval checkGraph "NovemberPE.profit" 22 18 NovemberPE_profit
#eval checkGraph "NovemberPE.freeCash" 22 18 NovemberPE_freeCash
#eval checkGraph "NovemberPE.cy" 22 18 NovemberPE_cy
#eval checkGraph "NovemberPE.sustainPE" 22 18 NovemberPE_sustainPE
#eval checkGraph "NovemberPE.operatingBuy" 22 18 NovemberPE_operatingBuy
#eval checkGraph "NovemberPE.buy" 22 18 NovemberPE_buy
#eval checkRows "MayBook" MayBook ReportModels.Thesis.MayBook.scenarios
#eval checkGraph "MayBook.ops" 5 9 MayBook_ops
#eval checkGraph "MayBook.earnings" 5 9 MayBook_earnings
#eval checkGraph "MayBook.valuation" 5 9 MayBook_valuation
#eval checkGraph "MayBook.ratingCheck" 5 9 MayBook_ratingCheck
#eval checkRows "Guidance" Guidance ReportModels.Thesis.Guidance.scenarios
#eval checkGraph "Guidance.ops" 1 10 Guidance_ops
#eval checkGraph "Guidance.earnings" 1 10 Guidance_earnings
#eval checkGraph "Guidance.valuation" 1 10 Guidance_valuation
#eval checkGraph "Guidance.ratingCheck" 1 10 Guidance_ratingCheck
#eval checkRows "Blackwell" Blackwell ReportModels.Thesis.Blackwell.scenarios
#eval checkGraph "Blackwell.ops" 1 10 Blackwell_ops
#eval checkGraph "Blackwell.earnings" 1 10 Blackwell_earnings
#eval checkGraph "Blackwell.valuation" 1 10 Blackwell_valuation
#eval checkGraph "Blackwell.ratingCheck" 1 10 Blackwell_ratingCheck
#eval checkRows "Inventory" Inventory ReportModels.Thesis.Inventory.scenarios
#eval checkGraph "Inventory.ops" 1 11 Inventory_ops
#eval checkGraph "Inventory.earnings" 1 11 Inventory_earnings
#eval checkGraph "Inventory.valuation" 1 11 Inventory_valuation
#eval checkGraph "Inventory.ratingCheck" 1 11 Inventory_ratingCheck
#eval checkRows "RollForward" RollForward ReportModels.Thesis.RollForward.scenarios
#eval checkGraph "RollForward.ops" 1 11 RollForward_ops
#eval checkGraph "RollForward.earnings" 1 11 RollForward_earnings
#eval checkGraph "RollForward.valuation" 1 11 RollForward_valuation
#eval checkGraph "RollForward.ratingCheck" 1 11 RollForward_ratingCheck
