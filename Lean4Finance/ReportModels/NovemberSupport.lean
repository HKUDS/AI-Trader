module
public import ResearchCore.MetricPolicy
@[expose] public section
set_option autoImplicit false
namespace ReportModels.NovemberSupport

/-- Each proposition means that a matching quantitative bound is certified,
    not that the issuer has mentioned the driver. Source policy is held fixed.
    Direct orders and a bridge from the industry aggregate are alternative paths. -/
structure Support where
  scope : Prop
  other : Prop
  realize : Prop
  procure : Prop
  capture : Prop
  fund : Prop
  ready : Prop
  paid : Prop
  memory : Prop
  pack : Prop
  price : Prop
  deduct : Prop
  timing : Prop
  shares : Prop
  ratio : Prop
  pricingRule : Prop
  cost : Prop
  cfo : Prop

def channel (s : Support) := s.realize ∧ s.procure ∧ s.capture ∧ s.fund ∧ s.ready
def orders (s : Support) := channel s ∨ s.paid
def supplyGate (s : Support) := s.memory ∧ s.pack
def delivery (s : Support) := orders s ∧ supplyGate s
def sales (s : Support) := s.scope ∧ s.other ∧ delivery s ∧ s.price
def marginFromCosts (s : Support) := s.price ∧ s.cost
def profit (s : Support) := sales s ∧ s.deduct
def freeCash (s : Support) := profit s ∧ s.cfo
def cy (s : Support) := profit s ∧ s.timing ∧ s.shares
def sustainPE (s : Support) := s.pricingRule
def operatingBuy (s : Support) := cy s
def buy (s : Support) := operatingBuy s ∨ s.ratio

def common (s : Support) :=
  s.scope ∧ s.other ∧ s.memory ∧ s.pack ∧ s.price ∧ s.deduct ∧ s.timing ∧ s.shares

theorem operating_paths (s : Support) :
    operatingBuy s ↔ common s ∧ (s.paid ∨ channel s) := by
  unfold operatingBuy cy profit sales delivery orders supplyGate common
  constructor
  · rintro ⟨⟨⟨a,b,⟨c,d,e⟩,f⟩,g⟩,h,i⟩
    exact ⟨⟨a,b,d,e,f,g,h,i⟩,c.symm⟩
  · rintro ⟨⟨a,b,d,e,f,g,h,i⟩,c⟩
    exact ⟨⟨⟨a,b,⟨c.symm,d,e⟩,f⟩,g⟩,h,i⟩

theorem all_paths (s : Support) :
    buy s ↔ s.ratio ∨ (common s ∧ s.paid) ∨ (common s ∧ channel s) := by
  rw [buy, operating_paths, and_or_left, or_comm]

theorem funding_needed_without_bypass (s : Support)
    (nonePaid : ¬ s.paid) (noRatio : ¬ s.ratio) (h : buy s) : s.fund ∧ s.ready := by
  rcases (all_paths s).mp h with r | p | c
  · exact (noRatio r).elim
  · exact (nonePaid p.2).elim
  · exact c.2.2.2.2

theorem missing_capacity (s : Support) (gap : ¬ s.memory ∨ ¬ s.pack) : ¬ operatingBuy s := by
  intro h
  have k := ((operating_paths s).mp h).1
  exact gap.elim (fun x => x k.2.2.1) (fun x => x k.2.2.2.1)

theorem disclosure_is_not_proof (s : Support) (ha : ¬ s.ratio)
    (hb : ¬ s.paid) (hc : ¬ s.fund) : ¬ buy s :=
  fun h => hc (funding_needed_without_bypass s hb ha h).1

end ReportModels.NovemberSupport
