module
public import ResearchCore.CompanyRevisions
public import ResearchCore.SourceAudit
public import ResearchCore.Thesis
public import ResearchCore.FinDSL

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.FinancialOntology

/-- Identifiers in the published catalogue have semantic identity, not equality of observations. -/
structure Context where
  concept : String
  issuer : String
  period : String
  unit : String
  accounting : Option String
  shareBasis : Option String
  vintage : String
  role : String
  deriving DecidableEq

def interchangeable (a b : Context) : Bool :=
  decide (a = b) && a.accounting.isSome && a.shareBasis.isSome

theorem missing_basis (a b : Context) (h : a.accounting = none) : interchangeable a b = false := by
  simp [interchangeable,h]

theorem same_concept (a b : Context) (h : interchangeable a b = true) :
    a.concept = b.concept ∧ a.period = b.period ∧ a.issuer = b.issuer ∧ a.vintage = b.vintage := by
  simp only [interchangeable,Bool.and_eq_true,decide_eq_true_eq] at h
  rw [h.1.1]
  simp

def base (n : ℚ) := n
def ratio (a b : ℚ) := a / b
def scaleBillion (n : ℚ) := n * 1000
def fraction (pct : ℚ) := pct / 100
def spread (w g : ℚ) := w-g
def delta (current prior : ℚ) := current-prior
def priorPV (priorNet w g : ℚ) := ResearchCore.Thesis.discountedValue (priorNet-10) w g 1 1 0 0 1
def discount (own peer : ℚ) := 100*(1-own/peer)
def shareProxy (capBillion spot : ℚ) := scaleBillion capBillion / spot
def bookProxy (price pb : ℚ) := price / pb
def hurdle (spot pct : ℚ) := spot * (1 + pct / 100)
def preSplit (target newPerOld : ℚ) := target / newPerOld
def contribution (base growthPct : ℚ) := base * growthPct / 100
def complement (x : ℚ) := 1 - x
def scale (x k : ℚ) := x*k
def bvTarget (bvps pb : ℚ) := bvps * pb
def marginRate (profit sales : ℚ) := ResearchCore.Finance.ratioPercent sales profit
def lowerBuy (price target dividend threshold : ℚ) :=
  decide (hurdle price threshold < target + dividend)
def ratingGap (target quote dividend threshold : ℚ) :=
  target + dividend - hurdle quote threshold

theorem margin_formula (n d : ℚ) : marginRate n d = 100*n/d := rfl
theorem book_agrees (period : String) (b m : ℚ) (hb : 0 < b) (hm : 0 < m) :
    ResearchCore.CompanyRevisions.strictPB (period:=period) (some ⟨b⟩) m = some (bvTarget b m) := by
  simp [ResearchCore.CompanyRevisions.strictPB,hb,hm,bvTarget]

theorem rating_agrees (p t d h : ℚ) (hp : 0 < p) :
    lowerBuy p t d h = true ↔ h < ResearchCore.InvestmentChain.totalReturn t p d := by
  rw [ResearchCore.InvestmentChain.buy_iff_price_hurdle t p d h hp]
  exact ⟨of_decide_eq_true, decide_eq_true⟩

theorem scale_roundtrip (x : ℚ) : scaleBillion x / 1000 = x := by
  unfold scaleBillion
  ring

end ResearchCore.FinancialOntology
