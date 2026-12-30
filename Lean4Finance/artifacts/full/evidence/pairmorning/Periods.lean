import Init
namespace Bounds
set_option maxHeartbeats 3000000
theorem mulBounds {a b l r u v : Rat} (ha : l ≤ a ∧ a ≤ r) (hb : u ≤ b ∧ b ≤ v)
  (p : 0 ≤ l) (q : 0 ≤ u) : l * u ≤ a * b ∧ a * b ≤ r * v := by
  exact ⟨Rat.le_trans (Rat.mul_le_mul_of_nonneg_right ha.1 q)
          (Rat.mul_le_mul_of_nonneg_left hb.1 (Rat.le_trans p ha.1)),
         Rat.le_trans (Rat.mul_le_mul_of_nonneg_right ha.2 (Rat.le_trans q hb.1))
          (Rat.mul_le_mul_of_nonneg_left hb.2 (Rat.le_trans (Rat.le_trans p ha.1) ha.2))⟩

-- Revenue in USD bn. Factor = 1 + CAGR as a fraction. Inclusive display bands.
theorem twoIntervals (start finish factor : Rat)
    (s : (365 / 2 : Rat) ≤ start)
    (e : finish ≤ (499 / 2 : Rat))
    (r : (257 / 200 : Rat) ≤ factor)
    (growth : finish = start * factor * factor) : False := by
  have hp : (0 : Rat) ≤ (257 / 200 : Rat) := by decide +kernel
  have ha : (0 : Rat) ≤ (365 / 2 : Rat) := by decide +kernel
  have first := mulBounds ⟨s, Rat.le_refl⟩ ⟨r, Rat.le_refl⟩ ha hp
  have second := mulBounds first ⟨r, Rat.le_refl⟩ (Rat.mul_nonneg ha hp) hp
  rw [growth] at e
  exact (by decide +kernel : ¬ (365 / 2 : Rat) * (257 / 200 : Rat) * (257 / 200 : Rat) ≤ (499 / 2 : Rat)) (Rat.le_trans second.1 e)
-- A different start year already printed on p.7 gives a compatible three-interval reading.
theorem threeIntervals :
    (115 : Rat) * (257 / 200 : Rat) * (257 / 200 : Rat) * (257 / 200 : Rat) ≤ 249 ∧
    (249 : Rat) ≤ 115 * (259 / 200 : Rat) * (259 / 200 : Rat) * (259 / 200 : Rat) := by decide +kernel
#print axioms Bounds.twoIntervals
#print axioms Bounds.threeIntervals
end Bounds
