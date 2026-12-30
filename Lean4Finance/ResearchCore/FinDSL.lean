module
public import ResearchCore.Thesis
public import ReportModels.NovemberSupport

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.FinDSL
open ResearchCore.Thesis

/-- A failed proof is not a negative observation. -/
inductive Status where
  | supported | refuted | unknown
  deriving Repr, DecidableEq

def both : Status → Status → Status
  | .refuted, _ | _, .refuted => .refuted
  | .supported, .supported => .supported
  | _, _ => .unknown

def either : Status → Status → Status
  | .supported, _ | _, .supported => .supported
  | .refuted, .refuted => .refuted
  | _, _ => .unknown

inductive Rule where
  | fact (id : Nat)
  | require (left right : Rule)
  | alternative (left right : Rule)
  deriving Repr

def evaluate (s : Nat → Status) : Rule → Status
  | .fact i => s i
  | .require a b => both (evaluate s a) (evaluate s b)
  | .alternative a b => either (evaluate s a) (evaluate s b)

inductive Purpose where
  | issuer | scenario | comparison
  deriving Repr, DecidableEq

structure Mandate where
  quote : ℚ
  dividend : ℚ
  floor : ℚ
  ceiling : Option ℚ
  deriving Repr

def rate (m : Mandate) (t : ℚ) : Bool :=
  let proceeds := (t+m.dividend)*100
  decide (m.quote*(100+m.floor) < proceeds) &&
    m.ceiling.all (fun c => decide (proceeds ≤ m.quote*(100+c)))

def judge (policy : Option Mandate) (t : ℚ) : Status :=
  match policy with
  | none => .unknown
  | some m =>
    if m.quote ≤ 0 ∨ m.dividend < 0 ∨ (m.ceiling.isSome ∧ m.ceiling.getD m.floor ≤ m.floor)
    then .unknown else if rate m t then .supported else .refuted

structure Report where
  model : Case
  policy : Option Mandate
  purpose : Purpose
  availableOn : Nat
  deriving Repr

structure Trace where
  delivered : ℚ
  sales : ℚ
  profit : ℚ
  freeCash : ℚ
  price : ℚ
  hurdlePass : Bool
  numerical : Status
  deriving Repr, DecidableEq

def run (cutoff : Nat) (r : Report) : Option Trace :=
  if r.availableOn ≤ cutoff ∧ valid r.model = true then
    let a := r.model
    some ⟨delivered a.ops, sales a.ops, net a.ops, fcf (cash a) (net a.ops),
      target a, beats a, judge r.policy (target a)⟩
  else none

/-- Mechanism numbers alone never assert a brokerage decision. -/
def certified (cutoff : Nat) (r : Report) (evidence : Status) : Status :=
  match run cutoff r with
  | none => .unknown
  | some v =>
    if r.purpose = .issuer ∧ evidence = .supported then v.numerical else .unknown

def growth (a b : ℚ) : Option ℚ :=
  if 0 < a then some ((b-a)*100/a) else none

/-- Keep a pricing certificate independent of the numerical decision model.
    The legacy Prop only represents availability of positive evidence. -/
def bridge (s : ReportModels.NovemberSupport.Support) (pricing : Status) :=
  {s with pricingRule := pricing = Status.supported}

end ResearchCore.FinDSL
