module
public import ResearchCore.ReportRoutes

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.JointResearch

inductive Broker where
  | dbs | phillip
  deriving DecidableEq, Repr

structure Note where
  broker : Broker
  day : Nat
  quoteDay : Option Nat
  target : ℚ
  prior : Option ℚ
  split : ℚ
  rating : String
  deriving Repr

def adjusted (n : Note) := n.target / n.split

/-- The predecessor cited by the later body text must refer to the same share unit. -/
def transition (a b : Note) : Bool :=
  decide (a.day < b.day ∧ a.broker = b.broker ∧ 0 < a.split ∧ 0 < b.split ∧
    b.prior = some (adjusted a * b.split))

def online (cut : Nat) (n : Note) :=
  decide (n.day ≤ cut) && match n.quoteDay with
  | none => true
  | some d => decide (d ≤ cut)

theorem no_future_quote (n : Note) (cut d : Nat) (h : n.quoteDay = some d) (late : cut < d) :
    online cut n = false := by
  simp [online,h,not_le.mpr late]

theorem no_cross_link (a b : Note) (h : a.broker ≠ b.broker) :
    transition a b = false := by simp [transition,h]

theorem split_invariant (v q k : ℚ) (hk : 0 < k) (hq : 0 < q) :
    (v/k)/(q/k) - 1 = v/q - 1 := by field_simp

/-- Cumulative actual divided by a percentage of the fiscal forecast.
    Closed bounds allow 0.5 USD million and 0.5 percentage point, including ties. -/
structure Reading where
  actual : ℚ
  pct : ℚ
  deriving Repr

def lower (r : Reading) := (r.actual - 1/2)*100 / (r.pct+1/2)
def upper (r : Reading) := (r.actual + 1/2)*100 / (r.pct-1/2)
def within (r : Reading) (forecast : ℚ) := lower r ≤ forecast ∧ forecast ≤ upper r
def centerFits (r : Reading) (forecast : ℚ) :=
  r.pct-1/2 ≤ 100*r.actual/forecast ∧ 100*r.actual/forecast ≤ r.pct+1/2

theorem enclose (r : Reading) (f x : ℚ) (pf : 0 < f) (pr : 1/2 < r.pct)
    (ha : r.actual-1/2 ≤ x ∧ x ≤ r.actual+1/2)
    (rate : r.pct-1/2 ≤ 100*x/f ∧ 100*x/f ≤ r.pct+1/2) :
    within r f := by
  rw [le_div_iff₀ pf,div_le_iff₀ pf] at rate
  unfold within lower upper
  rw [div_le_iff₀ (by linarith : 0 < r.pct+1/2),le_div_iff₀ (by linarith : 0 < r.pct-1/2)]
  constructor <;> linarith

/-- No joint denominator can fit this pair, even across the entire multiplier interval. -/
theorem gap (a b : Reading) (m : ℚ) (pos : 0 ≤ lower a) (pm : 0 ≤ m)
    (sep : upper b < lower a * m) :
    ¬ ∃ x y k, within a x ∧ within b y ∧ m ≤ k ∧ y = x*k := by
  rintro ⟨x,y,k,hx,hy,hk,e⟩
  have le := mul_le_mul hx.1 hk pm (pos.trans hx.1)
  exact (not_lt_of_ge (le.trans (e ▸ hy.2))) sep

/-- A percentage revision is not an absolute forecast. -/
def compatibleLevel (factor value : ℚ) := ∃ old : ℚ, 0 < old ∧ old*factor = value

theorem revision_not_level (factor value : ℚ) (hf : 0 < factor) (hv : 0 < value) :
    compatibleLevel factor value := by
  exact ⟨value/factor,div_pos hv hf,div_mul_cancel₀ _ hf.ne'⟩

theorem relative_change (sales profit revenueFactor profitFactor : ℚ)
    (hs : 0 < sales) (hr : 0 < revenueFactor) :
    profit*profitFactor / (sales*revenueFactor) =
    profit/sales * (profitFactor/revenueFactor) := by field_simp

end ResearchCore.JointResearch
