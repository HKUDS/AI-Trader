import Init
namespace Bounds
set_option maxHeartbeats 3000000
theorem mulBounds {a b l r u v : Rat} (ha : l ≤ a ∧ a ≤ r) (hb : u ≤ b ∧ b ≤ v)
  (p : 0 ≤ l) (q : 0 ≤ u) : l * u ≤ a * b ∧ a * b ≤ r * v := by
  exact ⟨Rat.le_trans (Rat.mul_le_mul_of_nonneg_right ha.1 q)
          (Rat.mul_le_mul_of_nonneg_left hb.1 (Rat.le_trans p ha.1)),
         Rat.le_trans (Rat.mul_le_mul_of_nonneg_right ha.2 (Rat.le_trans q hb.1))
          (Rat.mul_le_mul_of_nonneg_left hb.2 (Rat.le_trans (Rat.le_trans p ha.1) ha.2))⟩

theorem conflict0 (v_ebitda_fy27 v_ebitda_mgn_fy27 v_sales_fy27 : Rat)
    (hob0 : ((424152500000 / 1 : Rat) ≤ v_sales_fy27 ∧ v_sales_fy27 ≤ (424153500000 / 1 : Rat)))
    (hob1 : ((1329 / 2000 : Rat) ≤ v_ebitda_mgn_fy27 ∧ v_ebitda_mgn_fy27 ≤ (1331 / 2000 : Rat)))
    (hr4 : (v_sales_fy27 ≠ 0 ∧ (v_ebitda_mgn_fy27 = (v_ebitda_fy27 / v_sales_fy27))))
    (hob3 : ((281839500000 / 1 : Rat) ≤ v_ebitda_fy27 ∧ v_ebitda_fy27 ≤ (281840500000 / 1 : Rat)))
    : False := by
  have heq : v_ebitda_fy27 = v_ebitda_mgn_fy27 * v_sales_fy27 := by rw [hr4.2, Rat.div_mul_cancel hr4.1]
  have L := hob3
  have R := mulBounds hob1 hob0 (by decide +kernel) (by decide +kernel)
  rw [heq] at L
  have impossible := Rat.le_trans R.1 L.2
  exact (by decide +kernel : ¬ (1329 / 2000 : Rat) * (424152500000 / 1 : Rat) ≤ (281840500000 / 1 : Rat)) impossible
#print axioms Bounds.conflict0
theorem conflict1 (v_nm_fy27 v_np_fy27 v_sales_fy27 : Rat)
    (hob0 : ((233713500000 / 1 : Rat) ≤ v_np_fy27 ∧ v_np_fy27 ≤ (233714500000 / 1 : Rat)))
    (hob1 : ((424152500000 / 1 : Rat) ≤ v_sales_fy27 ∧ v_sales_fy27 ≤ (424153500000 / 1 : Rat)))
    (hr5 : (v_sales_fy27 ≠ 0 ∧ (v_nm_fy27 = (v_np_fy27 / v_sales_fy27))))
    (hob3 : ((1099 / 2000 : Rat) ≤ v_nm_fy27 ∧ v_nm_fy27 ≤ (1101 / 2000 : Rat)))
    : False := by
  have heq : v_np_fy27 = v_nm_fy27 * v_sales_fy27 := by rw [hr5.2, Rat.div_mul_cancel hr5.1]
  have L := hob0
  have R := mulBounds hob3 hob1 (by decide +kernel) (by decide +kernel)
  rw [heq] at L
  have impossible := Rat.le_trans L.1 R.2
  exact (by decide +kernel : ¬ (233713500000 / 1 : Rat) ≤ (1101 / 2000 : Rat) * (424153500000 / 1 : Rat)) impossible
#print axioms Bounds.conflict1
end Bounds
