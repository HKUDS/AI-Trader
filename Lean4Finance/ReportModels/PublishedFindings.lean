module
public import Mathlib.Tactic.Linarith
public import Mathlib.Tactic.NormNum
@[expose] public section
set_option autoImplicit false
namespace ReportModels.PublishedFindings

/-- USD million. Frozen printed figures, independent of all synthetic scenarios. -/
def prior : ℚ := 68127
def q1 : ℚ := 81615
def q2 : ℚ := 96221
def q3 : ℚ := 115844
def mayGuide : ℚ := 78000
def novGuide : ℚ := 130000

theorem may_midpoint : mayGuide - prior = 9873 ∧ q1 - prior = 13488 := by decide +kernel

/-- Even the top of the official range cannot yield an increment rounding
    to 13 billion, allowing 0.5 million on the prior printed actual. -/
theorem may_upper (g base : ℚ)
    (hg : g ≤ mayGuide*(1+2/100)) (hb : prior-1/2 ≤ base) :
    g - base < 12500 := by
  unfold mayGuide at hg
  unfold prior at hb
  linarith

theorem november_midpoint :
    q3 - q2 = 19623 ∧ novGuide - q3 = 14156 ∧ novGuide*(1+3/100)-q3 = 18056 := by
  decide +kernel

theorem november_no_record (g b c : ℚ)
    (hg : g ≤ novGuide*(1+3/100)) (hb : b ≤ q2+1/2) (hc : q3-1/2 ≤ c) :
    g-c < c-b := by
  unfold novGuide at hg
  unfold q2 at hb
  unfold q3 at hc
  linarith

theorem november_no_rate_record (g b c : ℚ)
    (hg : g ≤ novGuide*(1+3/100)) (hb : b ≤ q2+1/2) (hc : q3-1/2 ≤ c)
    (pb : 0 < b) : g/c - 1 < c/b - 1 := by
  have h := november_no_record g b c hg hb hc
  unfold q2 at hb
  unfold q3 at hc
  have hcb : b < c := by linarith
  rw [sub_lt_sub_iff_right,div_lt_div_iff₀ (pb.trans hcb) pb]
  nlinarith [mul_lt_mul_of_pos_right h pb, sq_nonneg (c-b)]

theorem unchanged_buy_arithmetic :
    (250 : ℚ) > 21951/100 * (1+10/100) ∧ (200 : ℚ) > 12553/100 * (1+15/100) := by
  decide +kernel

end ReportModels.PublishedFindings
