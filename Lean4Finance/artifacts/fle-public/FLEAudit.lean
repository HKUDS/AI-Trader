import Init
namespace FLE
def short : List String := ["R02", "R06a"]
def long : List String := ["R05b", "R09b", "R14"]
def passes (g : List String) (v : String → Bool) := g.all v
def gated (g : List String) (v : String → Bool) (raw : Rat) :=
  if passes g v then raw else 0

theorem gate_sets_disjoint : short.all (fun x => !(long.contains x)) = true := by decide +kernel
theorem gate_predicates_differ : ¬ ∀ v, passes short v = passes long v := by
  intro h
  have impossible := h (fun x => short.contains x)
  have ne : passes short (fun x => short.contains x) ≠ passes long (fun x => short.contains x) := by decide +kernel
  exact ne impossible

theorem score_change (v : String → Bool) (r : Rat) (hr : r ≠ 0)
    (h : passes short v ≠ passes long v) : gated short v r ≠ gated long v r := by
  unfold gated
  cases a : passes short v <;> cases b : passes long v <;> simp_all
  exact Ne.symm hr

-- RMB millions. Use the published rounded aggregates, unchanged holdings prices,
-- no other portfolio flows; fees reduce NAV when gross secondary sales settle.
def nav : Rat := 1296
def equity : Rat := 1111
def payout : Rat := 100
def cap : Rat := 95 / 100
def fee : Rat := 8 / 10000
def sales2 : Rat := 698 / 10
def sales3 : Rat := sales2 + 95
def postNAV (days sold cost : Rat) := nav - days * payout - sold * cost
def weight (days sold cost : Rat) := (equity - sold) / postNAV days sold cost
def headroom := nav - payout - equity / cap
theorem headroom_in_band : (25 : Rat) ≤ headroom ∧ headroom ≤ 27 := by decide +kernel
theorem headroom_rounded_not_exact : headroom = (504/19 : Rat) ∧ headroom ≠ 265/10 := by decide +kernel
theorem gross_path : weight 2 sales2 0 = cap ∧ weight 3 sales3 0 = cap := by decide +kernel
theorem after_fees : cap < weight 2 sales2 fee ∧ cap < weight 3 sales3 fee := by decide +kernel
theorem within_tolerance : weight 2 sales2 fee - cap ≤ 2/1000 ∧ weight 3 sales3 fee - cap ≤ 2/1000 := by decide +kernel
def boundary (d : Rat) := (equity - cap * (nav - d * payout)) / (1 - cap * fee)
theorem corrected : weight 2 (boundary 2) fee = cap ∧ weight 3 (boundary 3) fee = cap := by decide +kernel
#print axioms gate_sets_disjoint
#print axioms gate_predicates_differ
#print axioms score_change
#print axioms headroom_in_band
#print axioms headroom_rounded_not_exact
#print axioms gross_path
#print axioms after_fees
#print axioms within_tolerance
#print axioms corrected
end FLE
