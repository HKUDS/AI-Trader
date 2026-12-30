import UsLaw.Kernel.Basic

/-!
# Rules

A `Norm` is one rule stated by one subdivision of the Constitution, the Code or the CFR, in the Hohfeld-style
vocabulary of `NKind`: who bears it, what it requires, allows or does, under which conditions and exceptions, when, how
much, and where a definition applies. It cites (`refs`) the provisions it relies on as Lean places, so a rule cannot
point at a provision that does not exist; `quote` is the subdivision's own words, copied exactly (checked against the
official text when the module is generated; empty where the reading's quote was not found word for word).

`Coverage` accounts for one section: an `Item` per subdivision with words of its own, holding the rules it states
(none, for a heading or a lead-in), or marked as not yet read. Its theorems prove that every item sits on a
subdivision that exists, that every place a rule cites exists, and that every subdivision with words has its item.
-/

namespace UsLaw

inductive NKind where
  | duty | prohibition | permission | power | right | exemption | definition | penalty | effect | establishment
  | appropriation | procedure | purpose | other
  deriving DecidableEq, Repr, Inhabited

structure Norm where
  kind : NKind
  who : String
  what : String
  cond : List String := []
  exc : List String := []
  when : String := ""
  amt : String := ""
  scope : String := ""
  refs : List Loc := []
  quote : String
  deriving Repr, Inhabited

/-- One subdivision and the rules it states (`read = false`: not yet read, no claim either way). -/
structure Item where
  loc : Loc
  rules : List Norm
  read : Bool := true
  deriving Repr, Inhabited

/-- `xs` occurs in `ys` in order (each element of `xs` matched to a later element of `ys`). -/
def subseq : List (Option Nat) → List (Option Nat) → Bool
  | [], _ => true
  | _ :: _, [] => false
  | a :: as, b :: bs => if a == b then subseq as bs else subseq (a :: as) bs

structure Coverage where
  sec : Sec
  items : List Item
  /-- positions of the subdivisions with words of their own, in order (`none`: the section's own words) -/
  worded : List (Option Nat)
  deriving Repr, Inhabited

/-- Every item sits on a subdivision of this section that exists, and every place its rules cite exists. -/
def Coverage.ok (c : Coverage) : Bool :=
  c.items.all (fun it => it.loc.sec.id == c.sec.id && it.loc.valid && it.rules.all (fun n => n.refs.all Loc.valid))

/-- Every subdivision with words has its item, in order. -/
def Coverage.complete (c : Coverage) : Bool :=
  subseq c.worded (c.items.map (fun it => it.loc.idx))

end UsLaw
