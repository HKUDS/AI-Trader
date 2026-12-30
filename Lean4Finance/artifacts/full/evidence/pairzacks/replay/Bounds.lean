import Init
namespace Bounds
set_option maxHeartbeats 3000000
theorem mulBounds {a b l r u v : Rat} (ha : l ≤ a ∧ a ≤ r) (hb : u ≤ b ∧ b ≤ v)
  (p : 0 ≤ l) (q : 0 ≤ u) : l * u ≤ a * b ∧ a * b ≤ r * v := by
  exact ⟨Rat.le_trans (Rat.mul_le_mul_of_nonneg_right ha.1 q)
          (Rat.mul_le_mul_of_nonneg_left hb.1 (Rat.le_trans p ha.1)),
         Rat.le_trans (Rat.mul_le_mul_of_nonneg_right ha.2 (Rat.le_trans q hb.1))
          (Rat.mul_le_mul_of_nonneg_left hb.2 (Rat.le_trans (Rat.le_trans p ha.1) ha.2))⟩

theorem conflict0 (v_epsFwd12M v_fwdPEcur v_price v_priceTarget v_targetPE : Rat)
    (hob0 : ((7681 / 200 : Rat) ≤ v_targetPE ∧ v_targetPE ≤ (7683 / 200 : Rat)))
    (hob1 : ((1463 / 40 : Rat) ≤ v_fwdPEcur ∧ v_fwdPEcur ≤ (7317 / 200 : Rat)))
    (hob2 : ((31399 / 200 : Rat) ≤ v_priceTarget ∧ v_priceTarget ≤ (31401 / 200 : Rat)))
    (hr10 : (v_priceTarget = (v_targetPE * v_epsFwd12M)))
    (hr9 : (v_epsFwd12M ≠ 0 ∧ (v_fwdPEcur = (v_price / v_epsFwd12M))))
    (hob5 : ((5977 / 40 : Rat) ≤ v_price ∧ v_price ≤ (29887 / 200 : Rat)))
    : False := by
  have heq : v_fwdPEcur * v_priceTarget = v_targetPE * v_price := by
    have he : v_fwdPEcur * v_epsFwd12M = v_price := by rw [hr9.2, Rat.div_mul_cancel hr9.1]
    rw [hr10, ← Rat.mul_assoc, Rat.mul_comm v_fwdPEcur v_targetPE, Rat.mul_assoc, he]
  have L := mulBounds hob1 hob2 (by decide +kernel) (by decide +kernel)
  have R := mulBounds hob0 hob5 (by decide +kernel) (by decide +kernel)
  rw [heq] at L
  have impossible := Rat.le_trans L.1 R.2
  exact (by decide +kernel : ¬ (1463 / 40 : Rat) * (31399 / 200 : Rat) ≤ (7683 / 200 : Rat) * (29887 / 200 : Rat)) impossible
#print axioms Bounds.conflict0
end Bounds
