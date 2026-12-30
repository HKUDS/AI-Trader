module
public import ResearchCore.SourceAudit

@[expose] public section
set_option autoImplicit false

namespace ResearchCore.GlobalThesis
open ResearchCore.SourceAudit

/-- USD million. The same amount participates in every linked row and in the valuation. -/
structure Annual where
  sales : ℚ
  gross : ℚ
  ebitda : ℚ
  profit : ℚ
  fcf : ℚ
  capex : ℚ

structure Books where
  fy24 : Annual
  fy25 : Annual
  fy26 : Annual
  fy27 : Annual
  fy28 : Annual

/-- One latent amount pair must explain every use of its displayed cells.
    Keeping the bounds inside the relation also makes it meaningful in isolation. -/
def Linked (c : Cells) (x y : ℚ) : Prop :=
  InBox c x y (y/x) ∧ y = x * (y/x)

theorem clash (c : Cells) (h : MinimalConflict c) (x y : ℚ) : ¬ Linked c x y :=
  fun p => h.1 ⟨x,y,y/x,p⟩

/-- Explicit text is separated from claims about future realization.
    A positive earnings basis and a valid spot quote are required for a forward ratio. -/
structure Market where
  quote : ℚ
  forwardPE : ℚ
  targetPE : ℚ
  large : ℚ
  small : ℚ

/-- USD/share except shares (million) and profits (USD million).
    January 2027 lies in FY27. January 2028 lies in FY28. -/
structure World where
  books : Books
  cyProfit : ℚ
  shares : ℚ
  dividend : ℚ
  quotedEPS : ℚ
  jan27 : ℚ
  jan28 : ℚ
  q4Gross : ℚ
  orders : ℚ
  capacity : ℚ
  funded : ℚ
  deployed : ℚ

def cyEPS (w : World) := w.cyProfit / w.shares
def target (m : Market) (w : World) := m.targetPE * cyEPS w
def threshold (m : Market) (small : Bool) := if small then m.small else m.large
def buy (m : Market) (w : World) (small : Bool) : Prop :=
  Clears m.quote (target m w) (threshold m small) w.dividend

def allBuy (m : Market) (w : World) := buy m w false ∧ buy m w true
def neitherBuy (m : Market) (w : World) := ¬ buy m w false ∧ ¬ buy m w true

def multipleDomain (m : Market) (w : World) : Prop :=
  0 < w.shares ∧ 0 < w.cyProfit ∧ 0 ≤ w.dividend ∧ 0 < w.quotedEPS ∧
  m.forwardPE * w.quotedEPS = m.quote

theorem hurdle (m : Market) (w : World) (small : Bool)
    (hm : 0 < m.targetPE) (hs : 0 < w.shares) :
    buy m w small ↔
    ((m.quote * (1 + threshold m small / 100) - w.dividend) / m.targetPE) * w.shares < w.cyProfit := by
  unfold buy target cyEPS
  rw [value_iff _ _ _ _ _ hm, lt_div_iff₀ hs]

theorem peg_identification (m : Market) (w : World) (price : ℚ) (hm : 0 < m.targetPE) :
    target m w = price ↔ cyEPS w = price / m.targetPE := by
  unfold target
  rw [eq_div_iff hm.ne',mul_comm]

/-- Optional cash/operating interpretation. No quarterly profit split is inferred.
    Actual order value here is in USD million at the same realization prices. -/
def delivery (w : World) := min (w.orders * w.funded * w.deployed) w.capacity

def deliveryBridge (w : World) : Prop :=
  w.books.fy27.sales < w.orders ∧
  0 < w.funded ∧ w.funded ≤ 1 ∧ 0 < w.deployed ∧ w.deployed ≤ 1 ∧
  w.books.fy28.sales = delivery w

theorem demand_gate (w : World) (h : deliveryBridge w) :
    w.books.fy27.sales < w.books.fy28.sales ↔
      w.books.fy27.sales < w.orders * w.funded * w.deployed ∧
      w.books.fy27.sales < w.capacity := by
  rw [h.2.2.2.2.2]
  exact lt_min_iff

def costOfSales (a : Annual) := a.sales - a.gross
def belowGross (a : Annual) := a.gross - a.profit
def impliedCFO (a : Annual) := a.fcf + a.capex

theorem operating_bridge (a : Annual) :
    a.sales - costOfSales a - belowGross a = a.profit ∧
    impliedCFO a - a.capex = a.fcf := by
  unfold costOfSales belowGross impliedCFO
  constructor <;> ring

/-- Optional no-loss split and common earnings definition. Not inferred from the year labels alone. -/
def calendarBridge (w : World) : Prop :=
  0 ≤ w.jan27 ∧ w.jan27 ≤ w.books.fy27.profit ∧
  0 ≤ w.jan28 ∧ w.jan28 ≤ w.books.fy28.profit ∧
  w.cyProfit = w.books.fy28.profit - w.jan28 + w.jan27

theorem january_cut (m : Market) (w : World) (small : Bool)
    (hm : 0 < m.targetPE) (hs : 0 < w.shares) (hc : calendarBridge w) :
    buy m w small ↔ w.jan28 <
      w.books.fy28.profit + w.jan27 -
      (m.quote * (1 + threshold m small / 100) - w.dividend) / m.targetPE * w.shares := by
  rw [hurdle m w small hm hs,hc.2.2.2.2]
  constructor <;> intro h <;> linarith

/-- Applies only when the header forward P/E uses the target's earnings basis. -/
def commonEPS (w : World) := w.quotedEPS = cyEPS w

theorem common_price (m : Market) (w : World) (h : multipleDomain m w)
    (he : commonEPS w) (hf : 0 < m.forwardPE) :
    target m w = m.targetPE * (m.quote / m.forwardPE) := by
  have eq : w.quotedEPS = m.quote / m.forwardPE := by
    rw [eq_div_iff hf.ne',mul_comm]
    exact h.2.2.2.2
  unfold target
  rw [← he, eq]

/-- Relative 3-month calls have their own horizon and catalyst requirement.
    The published negative thresholds are interpreted literally, not 'corrected'. -/
def strongBuy (r3 : ℚ) (catalyst : Prop) := 20 < r3 ∧ catalyst
def hold12 (m : Market) (small : Bool) (r : ℚ) := -10 ≤ r ∧ r ≤ threshold m small
def fullyValuedLiteral (r : ℚ) := -10 < r ∧ r < 0
def sellLiteral (r3 : ℚ) (catalyst : Prop) := -20 < r3 ∧ r3 < 0 ∧ catalyst

end ResearchCore.GlobalThesis
