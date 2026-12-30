module
public import ResearchCore.Finance
public import Mathlib.Tactic.Linarith
public import Mathlib.Tactic.Ring

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.DeviceCosts
open ResearchCore.Finance

inductive QuotedNumber where
  | blank | dash | point (value : ℚ) | alternatives (values : List ℚ)
  deriving DecidableEq, Repr

def pointValue : QuotedNumber → Option ℚ
  | .point v => some v
  | _ => none

theorem alternatives_do_not_supply_a_point (xs : List ℚ) :
    pointValue (.alternatives xs) = none := rfl

theorem blank_and_dash_are_distinct : QuotedNumber.blank ≠ QuotedNumber.dash := by decide

structure CostShare (basis component : String) where
  percent : ℚ
  source : String
  nonnegative : 0≤percent
  bounded : percent≤100

/-- Unknown currency and unknown absolute total are explicit. -/
structure BOMTotal (basis : String) (currency : Option Currency) (role : EpistemicRole) where
  value : Option ℚ
  source : String

def componentCost {b k : String} {c : Option Currency} {r : EpistemicRole}
    (share : CostShare b k) (total : BOMTotal b c r) : Option ℚ :=
  total.value.map (fun v => v*share.percent/100)

theorem missing_total_stays_unknown {b k : String} {c : Option Currency} {r : EpistemicRole}
    (share : CostShare b k) (source : String) :
    componentCost share (⟨none,source⟩ : BOMTotal b c r) = none := rfl

def changedBOM (old removed added : ℚ) : ℚ := old-removed+added

theorem saving_bounded_by_removed (old removed added : ℚ) (ha : 0≤added) :
    old-changedBOM old removed added ≤ removed := by unfold changedBOM; linarith

theorem saving_equals_removed_iff_no_added (old removed added : ℚ) :
    old-changedBOM old removed added = removed ↔ added=0 := by unfold changedBOM; constructor <;> intro h <;> linarith

theorem removal_can_raise_total (old removed added : ℚ) (h : removed<added) :
    old<changedBOM old removed added := by unfold changedBOM; linarith

inductive Configuration where | allInOne | separate | unspecified
  deriving DecidableEq, Repr
structure DeviceQuote (product : String) (configuration : Configuration) (currency : Currency) where
  price : Option ℚ
  source : String
structure AddonBudget (product : String) (currency : Currency) where
  host : Option ℚ
  extras : Option ℚ
  source : String

def systemCost {p : String} {c : Configuration} {u : Currency}
    (device : DeviceQuote p c u) (additions : AddonBudget p u) : Option ℚ := do
  let price ← device.price
  let extras ← additions.extras
  match c with
  | .allInOne => pure (price+extras)
  | .separate => do
    let host ← additions.host
    pure (price+host+extras)
  | .unspecified => none

theorem missing_host_stays_unknown {p : String} {u : Currency}
    (device : DeviceQuote p .separate u) (extras : Option ℚ) (source : String) :
    systemCost device (⟨none,extras,source⟩ : AddonBudget p u) = none := by
  cases device with
  | mk price src => cases price <;> cases extras <;> rfl

theorem unknown_configuration_stays_unknown {p : String} {u : Currency}
    (device : DeviceQuote p .unspecified u) (additions : AddonBudget p u) :
    systemCost device additions = none := by
  cases device with
  | mk price src => cases additions with
    | mk host extras source => cases price <;> cases extras <;> rfl

theorem cheaper_label_can_cost_more (a b host extras : ℚ)
    (hlabel : a<b) (hhost : b-a<host+extras) :
    a<b ∧ b<a+host+extras := by constructor <;> linarith

end ResearchCore.DeviceCosts
