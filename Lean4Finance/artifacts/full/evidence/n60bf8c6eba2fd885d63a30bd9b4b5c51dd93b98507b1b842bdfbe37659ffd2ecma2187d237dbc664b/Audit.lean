import Init
namespace Applicability
private theorem timesInverse (d : Rat) (h : d ≠ 0) : d * (1 / d) = 1 := by
  rw [Rat.mul_comm, Rat.div_mul_cancel h]

private theorem cancel (x y d : Rat) (hd : d ≠ 0) (h : x * d = y * d) : x = y := by
  have eq := congrArg (fun t : Rat => t * (1 / d)) h
  change x * d * (1 / d) = y * d * (1 / d) at eq
  rw [Rat.mul_assoc, Rat.mul_assoc, timesInverse d hd, Rat.mul_one, Rat.mul_one] at eq
  exact eq

-- Either sales or cash flow may be the denominator. Spot and period shares are separate variables.
theorem aggregate_iff_same_shares (price total spot average : Rat)
    (hp : price ≠ 0) (ht : total ≠ 0) (ha : average ≠ 0) (hu : total / average ≠ 0) :
    price * spot / total = price / (total / average) ↔ spot = average := by
  have per : price / (total / average) * total = price * average := by
    have t := Rat.div_mul_cancel (a := total) ha
    calc
      _ = price / (total / average) * (total / average * average) := by rw [t]
      _ = _ := by rw [← Rat.mul_assoc, Rat.div_mul_cancel hu]
  constructor
  · intro h
    have e : price * spot = price * average := by
      rw [← Rat.div_mul_cancel (a := price * spot) ht, h, per]
    exact cancel spot average price hp (by rw [Rat.mul_comm spot, Rat.mul_comm average, e])
  · intro h
    apply cancel _ _ total ht
    rw [Rat.div_mul_cancel ht, per, h]
#print axioms Applicability.aggregate_iff_same_shares
end Applicability
