module
public import ReportModels.NovemberTable

@[expose] public section
set_option autoImplicit false
set_option maxHeartbeats 1400000
namespace ReportModels.NovemberGlobal

open ResearchCore.SourceAudit ResearchCore.GlobalThesis ReportModels.NovemberTable

/-- Analyst expectations interpreted as intervals. The quarterly guidance is used
    as a conditional plan only; the approximate management growth is not an equality. -/
def operatingPlan (w : World) : Prop :=
  w.books.fy27.sales < w.books.fy28.sales ∧
  w.books.fy27.profit < w.books.fy28.profit ∧
  0 < w.books.fy28.fcf ∧ 0 < w.books.fy28.capex ∧
  72 * w.books.fy28.sales ≤ 100 * w.books.fy28.gross ∧
  100 * w.books.fy28.gross ≤ 73 * w.books.fy28.sales ∧
  71 * 130000 ≤ 100 * w.q4Gross ∧ 100 * w.q4Gross ≤ 72 * 130000 ∧
  0 < w.books.fy27.gross - w.q4Gross ∧
  w.books.fy27.gross - w.q4Gross ≤ w.books.fy27.sales - 130000

/-- One common ledger. Forecast numbers are conditions, not realized outcomes.
    No price target or recommendation is part of the premises. -/
def anchor (w : World) : Prop :=
  withinPrint w.books ∧ operatingPlan w ∧ multipleDomain market w

def system (useRule : Test → Bool) (w : World) : Prop :=
  anchor w ∧ ∀ k, useRule k = true → rule k w.books

def original := system (fun _ => true)
def reconciled := system kept

/-- An unsatisfiable joint theory cannot certify an investment conclusion. -/
theorem no_original : ¬ ∃ w, original w := by
  rintro ⟨w,h⟩
  have impossible := mustKeep .yoyNetProfit2028 w.books (h.2 _ rfl)
  contradiction

theorem no_original_counterexample : ¬ ∃ w, original w ∧ ¬ allBuy market w := by
  rintro ⟨w,h,_⟩
  exact no_original ⟨w,h⟩

theorem original_not_certified : ¬ Forced original (allBuy market) :=
  fun h => no_original h.1

/-- Auxiliary scenario: infer the two fiscal share bases from their own fiscal P/Es.
    Monthly share levels are constant inside each fiscal year in this completion only. -/
def fiscalShares (profit multiple : ℚ) := profit * multiple / market.quote
def calendarShares (b : Books) :=
  (fiscalShares b.fy27.profit fyPE27 + 11 * fiscalShares b.fy28.profit fyPE28) / 12

/-- A deliberately stronger extension than the retained source constraints. The
    unreported dividend, monthly allocation, order-value cap and CY share bridge
    are not claims attributed to DBS. Only the January 2028 coordinate is varied. -/
def complete (j : ℚ) : World where
  books := amounts
  cyProfit := amounts.fy28.profit - j + amounts.fy27.profit/12
  shares := calendarShares amounts
  dividend := market.quote * snapshotYield / 100
  quotedEPS := market.quote / market.forwardPE
  jan27 := amounts.fy27.profit / 12
  jan28 := j
  q4Gross := 130000 * (71+72) / 200
  orders := amounts.fy28.sales
  capacity := amounts.fy28.sales
  funded := 1
  deployed := 1

def extended (w : World) : Prop :=
  reconciled w ∧ calendarBridge w ∧ deliveryBridge w ∧
  w.shares = calendarShares w.books ∧ w.dividend = market.quote * snapshotYield / 100 ∧
  w.jan27 = w.books.fy27.profit/12 ∧ w.jan27 ≤ w.q4Gross ∧
  w.books.fy27.profit - w.jan27 ≤ w.books.fy27.gross - w.q4Gross

/-- Every point in a whole interval is feasible in the extended model. -/
theorem complete_ok (j : ℚ) (lo : 0 ≤ j) (hi : j ≤ amounts.fy28.profit) :
    extended (complete j) := by
  have pos : 0 < (complete j).cyProfit := by
    change 0 < amounts.fy28.profit - j + amounts.fy27.profit/12
    exact add_pos_of_nonneg_of_pos (sub_nonneg.mpr hi) (by decide +kernel)
  have base : anchor (complete j) := by
    refine ⟨center_ok, ?_, ?_⟩
    · change operatingPlan (complete 0)
      unfold operatingPlan
      decide +kernel
    · refine ⟨?_,pos,?_,?_,?_⟩ <;> simp only [complete] <;> decide +kernel
  have hc : calendarBridge (complete j) := by
    refine ⟨?_,?_,lo,hi,rfl⟩ <;> simp only [complete] <;> decide +kernel
  have hd : deliveryBridge (complete j) := by
    unfold deliveryBridge delivery
    simp only [complete]
    decide +kernel
  refine ⟨⟨base, fun k h => centerJoint k h⟩,hc,hd,rfl,rfl,rfl,?_,?_⟩ <;>
    simp only [complete] <;> decide +kernel

/-- This is a greatest satisfiable set of ratio links with ALL thirty amount
    ranges held fixed. This is not minimality over arbitrary edits to the PDF. -/
theorem maximal_reconciliation (mask : Test → Bool) :
    (∃ w, system mask w) ↔ ∀ k, mask k = true → kept k = true := by
  constructor
  · rintro ⟨w,h⟩ k hk
    exact mustKeep k w.books (h.2 k hk)
  · intro subset
    have e := complete_ok 0 le_rfl (by decide +kernel)
    exact ⟨complete 0, e.1.1, fun k h => e.1.2 k (subset k h)⟩

theorem fiscal_bridge_checked (a : Annual) (pe : ℚ) (hp : 0 < a.profit) (hm : 0 < pe) :
    market.quote / (a.profit / fiscalShares a.profit pe) = pe := by
  have hq : 0 < market.quote := by decide +kernel
  unfold fiscalShares
  field_simp

theorem actual_margin_and_cash :
    72 * amounts.fy28.sales < 100 * amounts.fy28.gross ∧
    100 * amounts.fy28.gross < 73 * amounts.fy28.sales ∧
    impliedCFO amounts.fy28 = 358150 ∧
    amounts.fy28.sales - costOfSales amounts.fy28 - belowGross amounts.fy28 = 397591 := by
  decide +kernel

theorem sales_vs_guidance :
    70 * amounts.fy27.sales < 100 * (amounts.fy28.sales - amounts.fy27.sales) ∧
    100 * (amounts.fy28.sales - amounts.fy27.sales) < 75 * amounts.fy27.sales := by
  decide +kernel

theorem delivery_necessary (w : World) (h : extended w) :
    w.books.fy27.sales < w.orders * w.funded * w.deployed ∧ w.books.fy27.sales < w.capacity :=
  (demand_gate w h.2.2.1).mp h.1.1.2.1.1

/-- A symbolic necessary and sufficient condition. No target was used. -/
theorem joint_hurdle (w : World) (h : reconciled w) (small : Bool) :
    buy market w small ↔
      ((market.quote * (1 + threshold market small / 100) - w.dividend) / market.targetPE) *
        w.shares < w.cyProfit :=
  hurdle _ _ _ (by decide +kernel) h.1.2.2.1

theorem exact_target_iff (w : World) :
    target market w = statedTarget ↔ cyEPS w = 200/13 :=
  peg_identification market w statedTarget (by decide +kernel)

theorem large_cut (w : World) :
    buy market w false ↔ 138083 / 1000 < target market w + w.dividend := by
  have eq : market.quote * (1 + threshold market false / 100) = 138083 / 1000 := by decide +kernel
  unfold buy Clears
  rw [eq]

theorem small_cut (w : World) :
    buy market w true ↔ 288719 / 2000 < target market w + w.dividend := by
  have eq : market.quote * (1 + threshold market true / 100) = 288719 / 2000 := by decide +kernel
  unfold buy Clears
  rw [eq]

def smooth := complete (397591 / 12 : ℚ)
def edge := complete (512994728237 / 3120000 : ℚ)
def smallEdge := complete (159051729579 / 1040000 : ℚ)
def matching := complete (128745541 / 2457 : ℚ)
def atPublished := complete (49969248167 / 979134 : ℚ)

/-- The search coordinates for these two cases did not use the published target. -/
theorem positive_model : extended smooth ∧ allBuy market smooth := by
  refine ⟨complete_ok _ (by decide +kernel) (by decide +kernel),?_⟩
  unfold allBuy buy Clears
  decide +kernel

theorem boundary_model : extended edge ∧ neitherBuy market edge ∧
    target market edge + edge.dividend = 138083 / 1000 := by
  refine ⟨complete_ok _ (by decide +kernel) (by decide +kernel),?_,by decide +kernel⟩
  unfold neitherBuy buy Clears
  decide +kernel

theorem two_joint_models :
    OpenQuestion reconciled (allBuy market) ∧ OpenQuestion extended (allBuy market) := by
  have a := positive_model
  have b := boundary_model
  exact ⟨⟨⟨smooth,a.1.1,a.2⟩,⟨edge,b.1.1,fun buyBoth => b.2.1.1 buyBoth.1⟩⟩,
         ⟨⟨smooth,a.1,a.2⟩,⟨edge,b.1,fun buyBoth => b.2.1.1 buyBoth.1⟩⟩⟩

theorem for_either_cap (small : Bool) : OpenQuestion reconciled (fun w => buy market w small) := by
  cases small
  · exact ⟨⟨smooth,positive_model.1.1,positive_model.2.1⟩,⟨edge,boundary_model.1.1,boundary_model.2.1.1⟩⟩
  · exact ⟨⟨smooth,positive_model.1.1,positive_model.2.2⟩,⟨edge,boundary_model.1.1,boundary_model.2.1.2⟩⟩

theorem controlled_pair :
    smooth.books = edge.books ∧ smooth.shares = edge.shares ∧
    smooth.quotedEPS = edge.quotedEPS ∧ smooth.dividend = edge.dividend ∧
    smooth.jan27 = edge.jan27 ∧ smooth.jan28 < edge.jan28 ∧
    delivery smooth = delivery edge := by
  exact ⟨rfl,rfl,rfl,rfl,rfl,by decide +kernel,rfl⟩

theorem continuous_boundary (j : ℚ) (small : Bool) :
    buy market (complete j) small ↔
      j < (if small then (159051729579 / 1040000 : ℚ) else (512994728237 / 3120000 : ℚ)) := by
  have hs : 0 < (complete j).shares := by
    change 0 < calendarShares amounts
    decide +kernel
  rw [hurdle _ _ _ (by decide +kernel) hs]
  have eq : (market.quote * (1 + threshold market small / 100) - market.quote * snapshotYield / 100) /
      market.targetPE * calendarShares amounts =
      amounts.fy28.profit + amounts.fy27.profit/12 -
      (if small then (159051729579 / 1040000 : ℚ) else (512994728237 / 3120000 : ℚ)) := by
    cases small <;> decide +kernel
  simp only [complete, eq]
  constructor <;> intro h <;> linarith

theorem below_boundary (j : ℚ) (lo : (512994728237 / 3120000 : ℚ) < j) (hi : j ≤ amounts.fy28.profit) :
    extended (complete j) ∧ target market (complete j) + (complete j).dividend < 138083 / 1000 := by
  refine ⟨complete_ok j (lt_trans (by decide +kernel) lo).le hi,?_⟩
  rw [← boundary_model.2.2]
  suffices ht : target market (complete j) < target market edge from add_lt_add_left ht edge.dividend
  unfold target cyEPS
  apply mul_lt_mul_of_pos_left _ (by decide +kernel)
  apply (div_lt_div_iff_of_pos_right (by decide +kernel : 0 < calendarShares amounts)).mpr
  simp only [edge, complete]
  linarith

/-- Feasibility of a published price is a separate inverse test. -/
theorem target_possible :
    extended atPublished ∧ target market atPublished = statedTarget := by
  exact ⟨complete_ok _ (by decide +kernel) (by decide +kernel), by decide +kernel⟩

theorem target_not_necessary : OpenQuestion reconciled (fun w => target market w = statedTarget) := by
  exact ⟨⟨atPublished,target_possible.1.1,target_possible.2⟩,
    ⟨smooth,positive_model.1.1,by decide +kernel⟩⟩

def givenTarget (w : World) := reconciled w ∧ target market w = statedTarget

theorem accepting_target : Forced givenTarget (allBuy market) := by
  refine ⟨⟨atPublished,target_possible.1.1,target_possible.2⟩,?_⟩
  intro w h
  have hd := h.1.1.2.2.2.2.1
  constructor
  · rw [large_cut,h.2]; unfold statedTarget; linarith
  · rw [small_cut,h.2]; unfold statedTarget; linarith

def aligned (w : World) := reconciled w ∧ commonEPS w

theorem aligned_price (w : World) (h : aligned w) :
    target market w = (12553 / 63 : ℚ) := by
  rw [common_price _ _ h.1.1.2.2 h.2 (by decide +kernel)]
  decide +kernel

theorem aligned_buy : Forced aligned (allBuy market) := by
  refine ⟨⟨matching,(complete_ok _ (by decide +kernel) (by decide +kernel)).1,
    by unfold commonEPS; decide +kernel⟩,?_⟩
  intro w h
  have hd := h.1.1.2.2.2.2.1
  constructor
  · rw [large_cut,aligned_price w h]; linarith
  · rw [small_cut,aligned_price w h]; linarith

theorem aligned_not_target (w : World) (h : aligned w) : target market w ≠ statedTarget := by
  rw [aligned_price w h]
  decide +kernel

/-- Conditional rounding test using a fixed policy peg of 13. No nearest-dollar
    rule is attributed to the analyst. The half-dollar interval is conservative. -/
theorem aligned_rounded (q f : ℚ) (hq : inside market.quote (1/200) q)
    (hf : inside market.forwardPE (1/200) f) :
    13 * (q/f) < 200 - 1/2 ∧ q * (1 + 15/100) < 13 * (q/f) := by
  unfold inside market at hq hf
  have hp : 0 < f := by linarith
  have hq' : 0 < q := by linarith
  have hi : q / f < (200 - 1/2)/13 := (div_lt_iff₀ hp).mpr (by linarith)
  have lo : q*(1+15/100)/13 < q/f := by
    rw [lt_div_iff₀ hp]
    nlinarith [mul_le_mul_of_nonneg_left hf.2 hq'.le]
  constructor <;> linarith

theorem historical_rule : Clears (20830/100) 250 15 0 ∧ Clears (20830/100) 250 10 0 := by
  unfold Clears
  decide +kernel

theorem literal_overlap :
    hold12 market true (-5) ∧ hold12 market false (-5) ∧ fullyValuedLiteral (-5) := by
  unfold hold12 fullyValuedLiteral
  decide +kernel

theorem catalyst_independent : strongBuy 21 True ∧ ¬ strongBuy 21 False ∧ sellLiteral (-5) True := by
  norm_num [strongBuy,sellLiteral]

theorem quotation_after_header : (20261118 : Nat) < 20261120 := by decide

/-- Sensitivity to an explicit extra interpretation: the 16 incompatible printed
    ratios could have used alternative bases. No such bases are disclosed. -/
def restated (w : World) : Prop :=
  extended w ∧ ∃ alt : Test → ℚ, ∀ k, changedBasis k w.books (alt k)

theorem restated_pair : OpenQuestion restated (allBuy market) := by
  refine ⟨⟨smooth, ⟨positive_model.1,?a⟩,positive_model.2⟩,
          ⟨edge, ⟨boundary_model.1,?b⟩,fun h => boundary_model.2.1.1 h.1⟩⟩
  all_goals exact ⟨fun k => baseNeeded k amounts,conditional_denominators⟩

/-- Additional predicates on this fixed fiscal and operating snapshot transfer
    to both witnesses. This does not cover predicates about the missing CY bridge. -/
def visible (w : World) :=
  (w.books,w.shares,w.dividend,w.quotedEPS,w.jan27,w.q4Gross,w.orders,w.capacity,w.funded,w.deployed)

theorem same_observables : visible smooth = visible edge := rfl

theorem preserved_evidence
    (E : Books × ℚ × ℚ × ℚ × ℚ × ℚ × ℚ × ℚ × ℚ × ℚ → Prop)
    (he : E (visible smooth)) :
    OpenQuestion (fun w => extended w ∧ E (visible w)) (allBuy market) := by
  exact ⟨⟨smooth,⟨positive_model.1,he⟩,positive_model.2⟩,
         ⟨edge,⟨boundary_model.1,same_observables ▸ he⟩,fun h => boundary_model.2.1.1 h.1⟩⟩

/-- Sufficient and necessary repair on the entire one-dimensional completion,
    not a guessed monthly profit cap. -/
theorem repair_iff (j : ℚ) :
    allBuy market (complete j) ↔ j < (159051729579 / 1040000 : ℚ) := by
  unfold allBuy
  rw [continuous_boundary,continuous_boundary]
  simp only [Bool.false_eq_true,ite_false,ite_true]
  exact ⟨fun h => h.2,fun h => ⟨lt_trans h (by decide +kernel),h⟩⟩

theorem exact_cashflow_irrelevance (w : World) (cash investment : ℚ) :
    target market {w with books := {w.books with fy28 :=
       {w.books.fy28 with fcf := cash, capex := investment}}} = target market w := rfl

/-- Rounded header values and fixed peg. The forecast quote is on the left of
    the equation even if its numerator and the peg EPS are the same. -/
theorem aligned_no_joint_target : ¬ ∃ w, aligned w ∧ target market w = statedTarget := by
  rintro ⟨w,h,e⟩
  exact aligned_not_target w h e

/-- The dividend is not fixed by the display yield. Demand a guarantee for every
    nonnegative 12-month dividend. No monthly split or share proxy in this theorem. -/
def guaranteed (w : World) (small : Bool) : Prop :=
  ∀ d : ℚ, 0 ≤ d → Clears market.quote (target market w) (threshold market small) d

def necessaryRatio (small : Bool) : ℚ := if small then 7245/10000 else 693/1000

theorem ratio_iff (w : World) (h : multipleDomain market w) (small : Bool) :
    guaranteed w small ↔ necessaryRatio small * w.quotedEPS < cyEPS w := by
  have eq : 819/100 * w.quotedEPS = 12553/100 := h.2.2.2.2
  constructor
  · intro hi
    have hz := hi 0 le_rfl
    cases small <;> simp [Clears,threshold,market,target,necessaryRatio] at hz ⊢ <;> linarith
  · intro hi d hd
    cases small <;> simp [Clears,threshold,market,target,necessaryRatio] at hi ⊢ <;> linarith

def zeroLarge := {complete (512779691 / 3120 : ℚ) with dividend := 0}
def zeroSmall := {complete (317960101 / 2080 : ℚ) with dividend := 0}
def zeroCase (small : Bool) := if small then zeroSmall else zeroLarge

theorem zero_ok (j : ℚ) (lo : 0 ≤ j) (hi : j ≤ amounts.fy28.profit) :
    let w := {complete j with dividend := 0}
    reconciled w ∧ calendarBridge w ∧ deliveryBridge w := by
  have h := complete_ok j lo hi
  have hv := h.1.1.2.2
  exact ⟨⟨⟨h.1.1.1,h.1.1.2.1,hv.1,hv.2.1,le_rfl,hv.2.2.2⟩,h.1.2⟩,h.2.1,h.2.2.1⟩

theorem ratio_edge (small : Bool) :
    let w := zeroCase small
    reconciled w ∧ calendarBridge w ∧ deliveryBridge w ∧
    cyEPS w = necessaryRatio small * w.quotedEPS ∧ ¬ buy market w small := by
  cases small
  · have z := zero_ok (512779691 / 3120 : ℚ) (by decide +kernel) (by decide +kernel)
    exact ⟨z.1,z.2.1,z.2.2,by decide +kernel,by unfold buy Clears; decide +kernel⟩
  · have z := zero_ok (317960101 / 2080 : ℚ) (by decide +kernel) (by decide +kernel)
    exact ⟨z.1,z.2.1,z.2.2,by decide +kernel,by unfold buy Clears; decide +kernel⟩

/-- Among all strict lower bounds relative to the snapshot forward EPS,
    this is the weakest sufficient one. Smaller bounds admit a failing witness. -/
theorem sharp_repair (b : ℚ) (small : Bool) :
    (∀ w, reconciled w → b * w.quotedEPS < cyEPS w → buy market w small) ↔
      necessaryRatio small ≤ b := by
  constructor
  · intro enough
    by_contra! low
    let w := zeroCase small
    have z := ratio_edge small
    have pos : 0 < w.quotedEPS := z.1.1.2.2.2.2.2.1
    have test : b * w.quotedEPS < cyEPS w := by
      rw [show cyEPS w = necessaryRatio small * w.quotedEPS from z.2.2.2.1]
      exact mul_lt_mul_of_pos_right low pos
    exact z.2.2.2.2 (enough w z.1 test)
  · intro hb w hw more
    have dom := hw.1.2.2
    have strict := lt_of_le_of_lt (mul_le_mul_of_nonneg_right hb dom.2.2.2.1.le) more
    exact (ratio_iff w dom small).mpr strict w.dividend dom.2.2.1

/-- One simultaneous source model with both strict ratios and both positive
    conclusions, establishing non-vacuity of the proposed repair. -/
theorem repair_feasible : ∃ w, reconciled w ∧
    7245/10000 * w.quotedEPS < cyEPS w ∧ allBuy market w := by
  exact ⟨smooth, positive_model.1.1, by decide +kernel, positive_model.2⟩

end ReportModels.NovemberGlobal
