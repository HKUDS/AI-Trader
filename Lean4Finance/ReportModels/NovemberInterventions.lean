module
public import ReportModels.NovemberMechanism
@[expose] public section
set_option autoImplicit false
set_option maxHeartbeats 2200000
namespace ReportModels.NovemberInterventions
open ReportModels.NovemberMechanism
open ReportModels.NovemberTable

/-- Constructed witnesses. Achievement of the displayed outputs is by calibration.
    These do not enter the source ledger or count as independent predictions. -/
def low : Funnel := ⟨4/5,1/2,1/2,4/5,77445/100000⟩

def calibrated : Inputs where
  funnel := low
  memory := 309780
  packaging := 309780
  priceIndex := 1
  otherSales := amounts.fy27.sales
  overlap := 0
  otherCost := 126123
  unitCost := 1/4
  launch := 0
  tariff := 0
  cashOpex := 51803
  depreciation := 0
  taxes := 80971
  otherNet := 0
  noncash := 0
  working := 39441
  capex := amounts.fy28.capex
  principal := 0
  jan27 := amounts.fy27.profit/12
  jan28 := amounts.fy28.profit/12
  shares := ReportModels.NovemberGlobal.smooth.shares
  dividend := 0

/-- At the lower margin bound. Tax and other cost here are synthetic residuals. -/
def floorCase : Inputs := { calibrated with
  otherCost := 12805624/100, taxes := 7903776/100 }

def bounds : Bounds :=
  ⟨low,309780,1,calibrated.jan28-calibrated.jan27,calibrated.shares⟩

theorem reproduce_by_design :
    sales calibrated = amounts.fy28.sales ∧ gross calibrated = amounts.fy28.gross ∧
    ebitda calibrated = amounts.fy28.ebitda ∧ net calibrated = amounts.fy28.profit ∧
    freeCash calibrated true = amounts.fy28.fcf ∧
    target calibrated = ResearchCore.GlobalThesis.target market ReportModels.NovemberGlobal.smooth := by
  decide +kernel

theorem nonvacuous (small : Bool) :
    valid floorCase ∧ admissible bounds small ∧
    ReportModels.NovemberSupport.operatingBuy (supports floorCase bounds small) ∧
    72/100 * sales floorCase = gross floorCase ∧ net floorCase = 397591 ∧ clears floorCase small := by
  cases small <;> unfold valid admissible fractions fraction ReportModels.NovemberSupport.operatingBuy
    ReportModels.NovemberSupport.cy ReportModels.NovemberSupport.profit ReportModels.NovemberSupport.sales
    ReportModels.NovemberSupport.delivery ReportModels.NovemberSupport.orders
    ReportModels.NovemberSupport.channel ReportModels.NovemberSupport.supplyGate supports
    clears ResearchCore.SourceAudit.Clears <;> decide +kernel

/-- Each one-factor intervention leaves the same other inputs untouched. -/
inductive Cut where
  | realize | procure | capture | fund | ready | memory | pack | price | scope | other

def intervene (k : Cut) : Inputs :=
  match k with
  | .realize => { calibrated with funnel := {low with realize := low.realize/2} }
  | .procure => { calibrated with funnel := {low with procure := low.procure/2} }
  | .capture => { calibrated with funnel := {low with capture := low.capture/2} }
  | .fund => { calibrated with funnel := {low with fund := low.fund/2} }
  | .ready => { calibrated with funnel := {low with ready := low.ready/2} }
  | .memory => { calibrated with memory := calibrated.memory/2 }
  | .pack => { calibrated with packaging := calibrated.packaging/2 }
  | .price => { calibrated with priceIndex := 9/10 }
  | .scope => { calibrated with overlap := 1 }
  | .other => { calibrated with otherSales := calibrated.otherSales - 1 }

theorem each_breaks_sales (k : Cut) :
    valid (intervene k) ∧ sales (intervene k) < 733933 := by
  cases k <;> unfold valid fractions fraction <;> decide +kernel

theorem smaller_miss_preserves_buy :
    sales (intervene .scope) < 733933 ∧ clears (intervene .scope) true := by
  unfold clears ResearchCore.SourceAudit.Clears
  decide +kernel

def finance (f : ℚ) : Inputs := {calibrated with funnel := {low with fund := f}}

theorem half_still_clears :
    clears calibrated true ∧ clears (intervene .fund) true := by
  unfold clears ResearchCore.SourceAudit.Clears
  decide +kernel

theorem execution_can_break_buy :
    clears calibrated true ∧ valid (finance 0) ∧ ¬ clears (finance 0) false := by
  unfold clears ResearchCore.SourceAudit.Clears valid fractions fraction
  decide +kernel

theorem finance_net (f : ℚ) (hi : f ≤ 4/5) :
    net (finance f) = 397591 - (309780 - 387225*f)*3/4 := by
  have vol : units (finance f) = 387225*f := by
    have elig : eligible (finance f).funnel = 387225*f := by
      norm_num [finance,calibrated,low,eligible,funded,awards,procurement,released,
        ResearchCore.MetricPolicy.billion,industry]
      ring
    unfold units
    rw [elig, min_eq_left]
    change 387225*f ≤ min (309780 : ℚ) 309780
    rw [min_self]
    linarith
  unfold net operating ebitda gross sales channelSales cost
  rw [vol]
  norm_num [finance,calibrated,amounts]
  ring

def fundCut (small : Bool) :=
  ((hurdle small * calibrated.shares / 13 - calibrated.jan27 + calibrated.jan28 - 397591)*4/3 + 309780) / 387225

theorem finance_cut (small : Bool) (f : ℚ) (hi : f ≤ 4/5) :
    clears (finance f) small ↔ fundCut small < f := by
  change hurdle small < 13 * ((net (finance f) - calibrated.jan28 + calibrated.jan27)/calibrated.shares) + 0 ↔ _
  rw [add_zero, ← mul_div_assoc,lt_div_iff₀ (by decide +kernel : 0 < calibrated.shares), finance_net f hi]
  unfold fundCut
  constructor <;> intro h <;> linarith

theorem pure_cash_change (x : Inputs) (k : ℚ) :
    let y := {x with working := x.working + k}
    freeCash y true = freeCash x true - k ∧ target y = target x := by
  simp only [freeCash,cfo,ite_true,net,operating,ebitda,gross,sales,channelSales,cost,units,target,eps,cyProfit]
  exact ⟨by ring,trivial⟩

end ReportModels.NovemberInterventions
