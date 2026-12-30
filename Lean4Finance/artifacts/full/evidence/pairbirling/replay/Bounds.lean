import Init
namespace Bounds
set_option maxHeartbeats 3000000
theorem mulBounds {a b l r u v : Rat} (ha : l ≤ a ∧ a ≤ r) (hb : u ≤ b ∧ b ≤ v)
  (p : 0 ≤ l) (q : 0 ≤ u) : l * u ≤ a * b ∧ a * b ≤ r * v := by
  exact ⟨Rat.le_trans (Rat.mul_le_mul_of_nonneg_right ha.1 q)
          (Rat.mul_le_mul_of_nonneg_left hb.1 (Rat.le_trans p ha.1)),
         Rat.le_trans (Rat.mul_le_mul_of_nonneg_right ha.2 (Rat.le_trans q hb.1))
          (Rat.mul_le_mul_of_nonneg_left hb.2 (Rat.le_trans (Rat.le_trans p ha.1) ha.2))⟩

theorem conflict0 (v_mktcap v_ps_ttm v_rev_ttm : Rat)
    (hob0 : ((148515000000 / 1 : Rat) ≤ v_rev_ttm ∧ v_rev_ttm ≤ (148525000000 / 1 : Rat)))
    (hob1 : ((4432500000000 / 1 : Rat) ≤ v_mktcap ∧ v_mktcap ≤ (4433500000000 / 1 : Rat)))
    (hob2 : ((6053 / 200 : Rat) ≤ v_ps_ttm ∧ v_ps_ttm ≤ (1211 / 40 : Rat)))
    (hr11 : (v_rev_ttm ≠ 0 ∧ (v_ps_ttm = (v_mktcap / v_rev_ttm))))
    : False := by
  have heq : v_mktcap = v_ps_ttm * v_rev_ttm := by rw [hr11.2, Rat.div_mul_cancel hr11.1]
  have L := hob1
  have R := mulBounds hob2 hob0 (by decide +kernel) (by decide +kernel)
  rw [heq] at L
  have impossible := Rat.le_trans R.1 L.2
  exact (by decide +kernel : ¬ (6053 / 200 : Rat) * (148515000000 / 1 : Rat) ≤ (4433500000000 / 1 : Rat)) impossible
#print axioms Bounds.conflict0
theorem conflict1 (v_fcf_ttm v_mktcap v_pfcf_ttm : Rat)
    (hr12 : (v_fcf_ttm ≠ 0 ∧ (v_pfcf_ttm = (v_mktcap / v_fcf_ttm))))
    (hob1 : ((4432500000000 / 1 : Rat) ≤ v_mktcap ∧ v_mktcap ≤ (4433500000000 / 1 : Rat)))
    (hob2 : ((12477 / 200 : Rat) ≤ v_pfcf_ttm ∧ v_pfcf_ttm ≤ (12479 / 200 : Rat)))
    (hob3 : ((72055000000 / 1 : Rat) ≤ v_fcf_ttm ∧ v_fcf_ttm ≤ (72065000000 / 1 : Rat)))
    : False := by
  have heq : v_mktcap = v_pfcf_ttm * v_fcf_ttm := by rw [hr12.2, Rat.div_mul_cancel hr12.1]
  have L := hob1
  have R := mulBounds hob2 hob3 (by decide +kernel) (by decide +kernel)
  rw [heq] at L
  have impossible := Rat.le_trans R.1 L.2
  exact (by decide +kernel : ¬ (12477 / 200 : Rat) * (72055000000 / 1 : Rat) ≤ (4433500000000 / 1 : Rat)) impossible
#print axioms Bounds.conflict1
end Bounds
