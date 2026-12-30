import Std
-- 数值来源：p23 FCF/ROIC，p24 WACC，p25 DCF/EP，p28 毛利率，p11/p16 收入预测。
namespace NVDA

def w : Nat := 11388
def cv : Nat := 4095366
def f33 : Nat := 355389
def epcv : Nat := 3878619
def shares : Nat := 2469
def nop : Nat := 374504
def g : Nat := 500
def roic : Nat := 17278
def wd : Nat := 888

theorem offbyone_overstates (c f w : Nat) (hw : 10000 ≤ w)
    (h : f * 10000 < c * (w - 10000)) :
    (c + f) * 10000 < c * w := by
  calc
    (c + f) * 10000 = c * 10000 + f * 10000 :=
      Nat.add_mul c f 10000
    _ < c * 10000 + c * (w - 10000) :=
      Nat.add_lt_add_left h (c * 10000)
    _ = c * w := by
      rw [← Nat.mul_add, Nat.add_sub_of_le hw]

theorem inst : (cv + f33) * 10000 < cv * w :=
  offbyone_overstates cv f33 w (by decide) (by decide)

theorem row2025 :
    w * 30381 ≤ 34598 * 10000 ∧
    34598 * 10000 < w * 30382 := by decide
theorem row2032 :
    w ^ 8 * 117220 ≤ 331615 * 10000 ^ 8 ∧
    331615 * 10000 ^ 8 < w ^ 8 * 117250 := by decide
theorem row2033_is_cv_at_8 :
    w ^ 8 * 1447700 ≤ cv * 10000 ^ 8 ∧
    cv * 10000 ^ 8 < w ^ 8 * 1447900 := by decide
theorem rowEP_is_cv_at_8 :
    w ^ 8 * 1371150 ≤ epcv * 10000 ^ 8 ∧
    epcv * 10000 ^ 8 < w ^ 8 * 1371250 := by decide

theorem reported_total : 705794 + 1447820 = 2153614 := by decide

-- p25：NOPLAT×(1-g/ROIC)/(WACC-g)复现CV，差异来自输入精度。
theorem cv_formula_bounds :
    (cv - 24) * roic * wd < nop * (roic - g) * 10000 ∧
    nop * (roic - g) * 10000 < (cv - 23) * roic * wd := by decide
theorem terminal_reinvestment_lt_3pct :
    g * 10000 < 300 * roic := by decide

-- CV隐含首期FCF与p23表列2033E FCF的差额。
theorem terminal_fcf_gap : f33 * 10000 < cv * wd := by decide
theorem terminal_gap_pv_gt_32000 :
    32000 * wd * w ^ 8 <
      (cv * wd - f33 * 10000) * 10000 ^ 8 := by decide
theorem terminal_gap_per_share_gt_1290 :
    shares * 1290 < 32000 * 100 := by decide

-- p28：72.72%非软件毛利率、100%软件毛利率上界下的混合毛利率。
theorem margin_41_insufficient :
    4100 * 10000 + (10000 - 4100) * 7272 < 8396 * 10000 := by decide
theorem margin_42_reaches :
    8396 * 10000 ≤ 4200 * 10000 + (10000 - 4200) * 7272 := by decide

-- p11/p16：FY24基数依次复合2025E—2029E共识增速。
def consDC29 : Nat := 47525 * 1953 * 1247 * 1113 * 1115 * 1152
theorem consensus_dc2029_bounds :
    165000 * 1000 ^ 5 < consDC29 ∧
    consDC29 < 166000 * 1000 ^ 5 := by decide
theorem dc2029_hf_over_2x_consensus :
    2 * consDC29 < 357934 * 1000 ^ 5 := by decide

theorem dcf_terminal_share :
    67 * 2153614 < 1447820 * 100 ∧
    1447820 * 100 < 68 * 2153614 := by decide
theorem dcf_front_share : 144014 * 100 < 7 * 2153614 := by decide
theorem ddm_terminal_share : 99 * 55515 < 55441 * 100 := by decide

-- 以下仅保留“CV按9年且另加2033E FCF”的反事实算术，不表示该口径正确。
theorem corrected_total : 705794 + 1381700 < 2153614 := by decide
theorem gap_gt_65000 :
    65000 * w ^ 9 <
      (cv * (w - 10000) - f33 * 10000) * 10000 ^ 8 := by decide
theorem per_share_gap : shares * 2630 < 65000 * 100 := by decide
theorem below_spot : 88428 - 2630 < 86001 := by decide
theorem below_target : 88428 - 2630 < 87500 := by decide

end NVDA
