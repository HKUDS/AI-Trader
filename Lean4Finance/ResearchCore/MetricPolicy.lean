module
public import ResearchCore.GlobalThesis

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.MetricPolicy

inductive Entity where
  | nvda | cloudIndustry
inductive Period where
  | fyJan (y : Nat) | cy (y : Nat) | quarter (y n : Nat) | forward | spot (day : Nat)
inductive Unit where
  | usdMillion | usdBillion | usdPerShare | millionShares | pct | pp | multiple
inductive Kind where
  | backlog | sales | gross | profit | ebitda | sbc | eps | target | rate | change | shares
inductive Policy where
  | gaap | nonGaapIn | nonGaapOut | undisclosed (series : String)
inductive Mode where
  | historical | forecast | guidance | scenario
structure Scope where
  issuer : Entity
  period : Period
  basis : Policy
  mode : Mode
  vintage : Nat

/-- Witnesses of provenance travel with results. No implicit change of scope or unit. -/
structure Metric (s : Scope) (k : Kind) (u : Unit) where
  value : ℚ
  source : String

variable {s : Scope} {k : Kind} {u : Unit}
def compareLike (a b : Metric s k u) := a.value - b.value
def billion (x : Metric s k .usdBillion) : Metric s k .usdMillion :=
  ⟨1000*x.value,x.source⟩
def rateGap (a b : Metric s .rate .pct) : Metric s .change .pp :=
  ⟨compareLike a b,a.source ++ "+" ++ b.source⟩

def includeSBC (p : Period) (v : Nat)
    (x : Metric ⟨.nvda,p,.nonGaapOut,.historical,v⟩ .ebitda .usdMillion)
    (c : Metric ⟨.nvda,p,.nonGaapOut,.historical,v⟩ .sbc .usdMillion) :
    Metric ⟨.nvda,p,.nonGaapIn,.scenario,v⟩ .ebitda .usdMillion :=
  ⟨x.value-c.value,x.source ++ "-" ++ c.source⟩

def calendarEPS (v : Nat) (policy : Policy)
    (net : Metric ⟨.nvda,.cy 2027,policy,.scenario,v⟩ .profit .usdMillion)
    (shares : Metric ⟨.nvda,.cy 2027,policy,.scenario,v⟩ .shares .millionShares) :
    Option (Metric ⟨.nvda,.cy 2027,policy,.scenario,v⟩ .eps .usdPerShare) :=
  if shares.value > 0 then some ⟨net.value/shares.value,net.source ++ "/" ++ shares.source⟩ else none

def price13 {p : Policy} {v : Nat}
    (eps : Metric ⟨.nvda,.cy 2027,p,.scenario,v⟩ .eps .usdPerShare) :
    Metric ⟨.nvda,.cy 2027,p,.scenario,v⟩ .target .usdPerShare := ⟨13*eps.value,eps.source⟩

def available (asOf : Nat) (_x : Metric s k u) : Bool := decide (s.vintage ≤ asOf)
theorem late {day : Nat} (h : day < s.vintage) (x : Metric s k u) :
    available day x = false := by simp [available,not_le.mpr h]

theorem no_zero_shares (v : Nat) (p : Policy)
    (n : Metric ⟨.nvda,.cy 2027,p,.scenario,v⟩ .profit .usdMillion)
    (q : Metric ⟨.nvda,.cy 2027,p,.scenario,v⟩ .shares .millionShares)
    (h : q.value ≤ 0) : calendarEPS v p n q = none := by
  simp [calendarEPS,not_lt.mpr h]

theorem conversion (x : Metric s k .usdBillion) :
    (billion x).value / 1000 = x.value := by unfold billion; simp

end ResearchCore.MetricPolicy
