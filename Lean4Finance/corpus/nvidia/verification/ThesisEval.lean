module
import ReportModels.ThesisBatch
public meta import ResearchCore.Thesis
public meta import ResearchCore.InvestmentChain
public meta import ResearchCore.Finance
public meta import ResearchCore.CompanyRevisions
public meta import ReportModels.NVDAInvestment
public meta import ReportModels.Thesis.NovemberPE
public meta import ReportModels.DBSMayPB
public meta import ReportModels.Thesis.MayBook
public meta import ReportModels.PhillipGuidance
public meta import ReportModels.Thesis.Guidance
public meta import ReportModels.PhillipRamp
public meta import ReportModels.Thesis.Blackwell
public meta import ReportModels.PhillipInventory
public meta import ReportModels.Thesis.Inventory
public meta import ReportModels.PhillipRoll
public meta import ReportModels.Thesis.RollForward
open ResearchCore.Thesis
def showQ (x : ℚ) : String := s!"{x.num}/{x.den}"
def runCase (slug : String) (make : Point → Case) (refPoint : Point) (preserves : Point → Bool)
    (scenarios reversals : List Point) (barrier : Point → ℚ) (meets : Point → Bool) : IO Unit := do
  for p in scenarios do
    let a := make p
    let o := a.ops
    let vals := [delivered o,sales o,costChange o,grossChange o,pretaxChange o,taxChange o,
      net o,cfo (cash a) (net o),fcf (cash a) (net o),target a,a.hurdle,target a-a.hurdle]
    let coords := [p.x1,p.x2,p.x3,p.x4,p.x5,p.x6]
    let point := String.intercalate "," (coords.map showQ)
    let out := String.intercalate "," (vals.map showQ)
    IO.println s!"CASE|{slug}|{point}|{out}|{valid a}|{beats a}|{preserves p}|{changed refPoint p}|{showQ (barrier p)}|{meets p}"
  for p in reversals do
    let coord := String.intercalate "," ([p.x1,p.x2,p.x3,p.x4,p.x5,p.x6].map showQ)
    IO.println s!"FLIP|{slug}|{coord}"
#eval runCase "dbs-nov" ReportModels.Thesis.NovemberPE.make ReportModels.Thesis.NovemberPE.refPoint ReportModels.Thesis.NovemberPE.preserves ReportModels.Thesis.NovemberPE.scenarios ReportModels.Thesis.NovemberPE.reversals ReportModels.Thesis.NovemberPE.reportBarrier ReportModels.Thesis.NovemberPE.meetsReport
#eval runCase "dbs-may" ReportModels.Thesis.MayBook.make ReportModels.Thesis.MayBook.refPoint ReportModels.Thesis.MayBook.preserves ReportModels.Thesis.MayBook.scenarios ReportModels.Thesis.MayBook.reversals ReportModels.Thesis.MayBook.reportBarrier ReportModels.Thesis.MayBook.meetsReport
#eval runCase "ai-guidance" ReportModels.Thesis.Guidance.make ReportModels.Thesis.Guidance.refPoint ReportModels.Thesis.Guidance.preserves ReportModels.Thesis.Guidance.scenarios ReportModels.Thesis.Guidance.reversals ReportModels.Thesis.Guidance.reportBarrier ReportModels.Thesis.Guidance.meetsReport
#eval runCase "blackwell" ReportModels.Thesis.Blackwell.make ReportModels.Thesis.Blackwell.refPoint ReportModels.Thesis.Blackwell.preserves ReportModels.Thesis.Blackwell.scenarios ReportModels.Thesis.Blackwell.reversals ReportModels.Thesis.Blackwell.reportBarrier ReportModels.Thesis.Blackwell.meetsReport
#eval runCase "inventory" ReportModels.Thesis.Inventory.make ReportModels.Thesis.Inventory.refPoint ReportModels.Thesis.Inventory.preserves ReportModels.Thesis.Inventory.scenarios ReportModels.Thesis.Inventory.reversals ReportModels.Thesis.Inventory.reportBarrier ReportModels.Thesis.Inventory.meetsReport
#eval runCase "roll-forward" ReportModels.Thesis.RollForward.make ReportModels.Thesis.RollForward.refPoint ReportModels.Thesis.RollForward.preserves ReportModels.Thesis.RollForward.scenarios ReportModels.Thesis.RollForward.reversals ReportModels.Thesis.RollForward.reportBarrier ReportModels.Thesis.RollForward.meetsReport
