module
public import ResearchCore.FinDSL
@[expose] public section
set_option autoImplicit false
namespace ResearchCore.FinDSL
open ResearchCore.Thesis

/-- Independent specification of positive and negative evidence. Not provable
    and refuted are different. Alternatives require every branch to fail for a refutation. -/
def supports (s : Nat → Status) : Rule → Prop
  | .fact i => s i = .supported
  | .require a b => supports s a ∧ supports s b
  | .alternative a b => supports s a ∨ supports s b

def opposes (s : Nat → Status) : Rule → Prop
  | .fact i => s i = .refuted
  | .require a b => opposes s a ∨ opposes s b
  | .alternative a b => opposes s a ∧ opposes s b

theorem positive (s : Nat → Status) (r : Rule) :
    evaluate s r = .supported ↔ supports s r := by
  induction r with
  | fact i => rfl
  | require a b ha hb =>
    rw [evaluate,supports,← ha,← hb]
    cases evaluate s a <;> cases evaluate s b <;> simp [both]
  | alternative a b ha hb =>
    rw [evaluate,supports,← ha,← hb]
    cases evaluate s a <;> cases evaluate s b <;> simp [either]

theorem negative (s : Nat → Status) (r : Rule) :
    evaluate s r = .refuted ↔ opposes s r := by
  induction r with
  | fact i => rfl
  | require a b ha hb =>
    rw [evaluate,opposes,← ha,← hb]
    cases evaluate s a <;> cases evaluate s b <;> simp [both]
  | alternative a b ha hb =>
    rw [evaluate,opposes,← ha,← hb]
    cases evaluate s a <;> cases evaluate s b <;> simp [either]

theorem undecided (s : Nat → Status) (r : Rule) :
    evaluate s r = .unknown ↔ ¬ supports s r ∧ ¬ opposes s r := by
  rw [← positive,← negative]
  cases evaluate s r <;> simp

theorem pricing_evidence (s : ReportModels.NovemberSupport.Support) (x : Status) :
    ReportModels.NovemberSupport.sustainPE (bridge s x) ↔ x = .supported := Iff.rfl

theorem source_gap (s : ReportModels.NovemberSupport.Support) :
    ¬ ReportModels.NovemberSupport.sustainPE (bridge s .unknown) ∧
    evaluate (fun _ => .unknown) (.fact 0) ≠ .refuted := by
  rw [pricing_evidence]; simp [evaluate]

/-- Semantics-preserving rule rewrite: absorb a redundant, stricter alternative. -/
theorem absorption (s : Nat → Status) (a b : Rule) :
    evaluate s (.alternative a (.require a b)) = evaluate s a := by
  simp only [evaluate]
  cases evaluate s a <;> cases evaluate s b <;> rfl

def join (a b : Rule) : Rule :=
  match a,b with
  | .fact i, .require (.fact j) _ => if i = j then a else .alternative a b
  | _, _ => .alternative a b

theorem join_ok (s : Nat → Status) (a b : Rule) :
    evaluate s (join a b) = either (evaluate s a) (evaluate s b) := by
  unfold join
  split
  · split
    · subst_vars; exact (absorption _ _ _).symm
    · rfl
  · rfl

def simplify : Rule → Rule
  | .fact i => .fact i
  | .require a b => .require (simplify a) (simplify b)
  | .alternative a b => join (simplify a) (simplify b)

theorem simplify_preserves (s : Nat → Status) (r : Rule) :
    evaluate s (simplify r) = evaluate s r := by
  induction r with
  | fact i => rfl
  | require a b ha hb => simp [simplify,evaluate,ha,hb]
  | alternative a b ha hb => simp [simplify,evaluate,join_ok,ha,hb]

/-- Mathematical return specification; the machine compares cross-products. -/
def specReturn (m : ResearchCore.FinDSL.Mandate) (t : ℚ) :=
  100*((t + m.dividend)/m.quote - 1)
def qualifies (m : ResearchCore.FinDSL.Mandate) (t : ℚ) : Prop :=
  m.floor < specReturn m t ∧ ∀ u, m.ceiling = some u → specReturn m t ≤ u

theorem amount_iff (p d t v : ℚ) (hp : 0 < p) :
    p*(100+v) < (t+d)*100 ↔ v < 100*((t+d)/p-1) := by
  have a : v < 100*((t+d)/p-1) ↔ (100+v)/100 < (t+d)/p := by
    constructor <;> intro h <;> linarith
  rw [a,lt_div_iff₀ hp]
  constructor <;> intro h <;> linarith

theorem rate_iff (m : ResearchCore.FinDSL.Mandate) (t : ℚ) (hp : 0 < m.quote) :
    rate m t = true ↔ qualifies m t := by
  unfold rate qualifies specReturn
  cases h : m.ceiling with
  | none => simp [amount_iff _ _ _ _ hp]
  | some u =>
    have reverse := not_congr (amount_iff m.quote m.dividend t u hp)
    simp only [not_lt] at reverse
    simp [amount_iff _ _ _ _ hp,reverse]

theorem missing_policy (t : ℚ) : judge none t = .unknown := rfl

theorem invalid_price (m : ResearchCore.FinDSL.Mandate) (t : ℚ) (h : m.quote ≤ 0) :
    judge (some m) t = .unknown := by simp [judge,h]

theorem late_rejected (r : Report) (cut : Nat) (h : cut < r.availableOn) :
    run cut r = none := by simp [run,not_le.mpr h]

theorem scenario_not_certified (r : Report) (cut : Nat) (s : Status) (h : r.purpose ≠ .issuer) :
    certified cut r s = .unknown := by
  unfold certified
  cases run cut r <;> simp [h]

/-- Direct P&L in contribution form, then separate cash-flow and valuation specs. -/
def incomeSpec (o : Ops) :=
  o.net0 + (min o.capacity o.demand * (o.deployment*o.funding) * (o.price-o.unitCost)
    + o.saving - o.ramp - o.charge) * (1-o.tax)

theorem profit_correct (o : Ops) : net o = incomeSpec o := by
  unfold net taxChange pretaxChange grossChange sales costChange delivered incomeSpec
  rw [min_comm o.capacity o.demand]; ring

def cashSpec (a : Case) := incomeSpec a.ops - a.capex - a.working + a.ops.charge

theorem cash_correct (a : Case) : fcf (cash a) (net a.ops) = cashSpec a := by
  rw [profit_correct]; unfold fcf cash cashFor cfo cashSpec; dsimp; ring

def priceSpec (a : Case) :=
  match a.route with
  | .earnings old w shares pe => pe*(incomeSpec a.ops + w*(old-incomeSpec a.ops))/shares
  | .book opening div other shares pb => pb*((opening+other-div)+incomeSpec a.ops/shares)
  | .discounted w g roll tail shield debt shares =>
    let normalized := (cashSpec a - shield)*(1+g)*tail
    ((cashSpec a + normalized/(w-g))*roll/(1+w)-debt)/shares

theorem price_correct (a : Case) : target a = priceSpec a := by
  unfold target value priceSpec
  cases a.route <;> simp only [discountedValue,profit_correct,cashSpec,fcf,cash,cashFor,cfo]
    <;> ring

theorem comparison_correct (a : Case) : beats a = true ↔ a.hurdle < priceSpec a := by
  simp [beats,price_correct]

theorem growth_correct (a b : ℚ) (h : 0 < a) :
    growth a b = some ((b/a-1)*100) := by
  simp [growth,h]
  field_simp

end ResearchCore.FinDSL
