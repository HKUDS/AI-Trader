import Init
namespace Bounds
set_option maxHeartbeats 3000000
theorem mulBounds {a b l r u v : Rat} (ha : l ≤ a ∧ a ≤ r) (hb : u ≤ b ∧ b ≤ v)
  (p : 0 ≤ l) (q : 0 ≤ u) : l * u ≤ a * b ∧ a * b ≤ r * v := by
  exact ⟨Rat.le_trans (Rat.mul_le_mul_of_nonneg_right ha.1 q)
          (Rat.mul_le_mul_of_nonneg_left hb.1 (Rat.le_trans p ha.1)),
         Rat.le_trans (Rat.mul_le_mul_of_nonneg_right ha.2 (Rat.le_trans q hb.1))
          (Rat.mul_le_mul_of_nonneg_left hb.2 (Rat.le_trans (Rat.le_trans p ha.1) ha.2))⟩

theorem conflict0 (v_ai_mkt_now v_ai_rev_base v_ai_share_now : Rat)
    (hob0 : ((79999500000 / 1 : Rat) ≤ v_ai_mkt_now ∧ v_ai_mkt_now ≤ (80000500000 / 1 : Rat)))
    (hob1 : ((3 / 400 : Rat) ≤ v_ai_share_now ∧ v_ai_share_now ≤ (17 / 2000 : Rat)))
    (hr4 : (v_ai_rev_base = (v_ai_mkt_now * v_ai_share_now)))
    (hob3 : ((63999500000 / 1 : Rat) ≤ v_ai_rev_base ∧ v_ai_rev_base ≤ (64000500000 / 1 : Rat)))
    : False := by
  have heq : v_ai_rev_base = v_ai_mkt_now * v_ai_share_now := hr4
  have L := hob3
  have R := mulBounds hob0 hob1 (by decide +kernel) (by decide +kernel)
  rw [heq] at L
  have impossible := Rat.le_trans L.1 R.2
  exact (by decide +kernel : ¬ (63999500000 / 1 : Rat) ≤ (80000500000 / 1 : Rat) * (17 / 2000 : Rat)) impossible
#print axioms Bounds.conflict0
theorem conflict1 (v_auto_mkt_now v_auto_rev_base v_auto_share_now : Rat)
    (hob0 : ((11 / 20000 : Rat) ≤ v_auto_share_now ∧ v_auto_share_now ≤ (13 / 20000 : Rat)))
    (hob1 : ((19999500000 / 1 : Rat) ≤ v_auto_mkt_now ∧ v_auto_mkt_now ≤ (20000500000 / 1 : Rat)))
    (hob2 : ((1199500000 / 1 : Rat) ≤ v_auto_rev_base ∧ v_auto_rev_base ≤ (1200500000 / 1 : Rat)))
    (hr5 : (v_auto_rev_base = (v_auto_mkt_now * v_auto_share_now)))
    : False := by
  have heq : v_auto_rev_base = v_auto_mkt_now * v_auto_share_now := hr5
  have L := hob2
  have R := mulBounds hob1 hob0 (by decide +kernel) (by decide +kernel)
  rw [heq] at L
  have impossible := Rat.le_trans L.1 R.2
  exact (by decide +kernel : ¬ (1199500000 / 1 : Rat) ≤ (20000500000 / 1 : Rat) * (13 / 20000 : Rat)) impossible
#print axioms Bounds.conflict1
theorem conflict2 (v_ai_mkt_y10 v_ai_rev_y10 v_ai_share_y10 : Rat)
    (hob0 : ((11 / 2000 : Rat) ≤ v_ai_share_y10 ∧ v_ai_share_y10 ≤ (13 / 2000 : Rat)))
    (hob1 : ((499999500000 / 1 : Rat) ≤ v_ai_mkt_y10 ∧ v_ai_mkt_y10 ≤ (500000500000 / 1 : Rat)))
    (hr6 : (v_ai_rev_y10 = (v_ai_mkt_y10 * v_ai_share_y10)))
    (hob3 : ((299999500000 / 1 : Rat) ≤ v_ai_rev_y10 ∧ v_ai_rev_y10 ≤ (300000500000 / 1 : Rat)))
    : False := by
  have heq : v_ai_rev_y10 = v_ai_mkt_y10 * v_ai_share_y10 := hr6
  have L := hob3
  have R := mulBounds hob1 hob0 (by decide +kernel) (by decide +kernel)
  rw [heq] at L
  have impossible := Rat.le_trans L.1 R.2
  exact (by decide +kernel : ¬ (299999500000 / 1 : Rat) ≤ (500000500000 / 1 : Rat) * (13 / 2000 : Rat)) impossible
#print axioms Bounds.conflict2
theorem conflict3 (v_auto_mkt_y10 v_auto_rev_y10 v_auto_share_y10 : Rat)
    (hob0 : ((29 / 20000 : Rat) ≤ v_auto_share_y10 ∧ v_auto_share_y10 ≤ (31 / 20000 : Rat)))
    (hob1 : ((199999500000 / 1 : Rat) ≤ v_auto_mkt_y10 ∧ v_auto_mkt_y10 ≤ (200000500000 / 1 : Rat)))
    (hob2 : ((29999500000 / 1 : Rat) ≤ v_auto_rev_y10 ∧ v_auto_rev_y10 ≤ (30000500000 / 1 : Rat)))
    (hr7 : (v_auto_rev_y10 = (v_auto_mkt_y10 * v_auto_share_y10)))
    : False := by
  have heq : v_auto_rev_y10 = v_auto_mkt_y10 * v_auto_share_y10 := hr7
  have L := hob2
  have R := mulBounds hob1 hob0 (by decide +kernel) (by decide +kernel)
  rw [heq] at L
  have impossible := Rat.le_trans L.1 R.2
  exact (by decide +kernel : ¬ (29999500000 / 1 : Rat) ≤ (200000500000 / 1 : Rat) * (31 / 20000 : Rat)) impossible
#print axioms Bounds.conflict3
end Bounds
