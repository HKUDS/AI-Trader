import Init
namespace Evidence
set_option maxHeartbeats 4000000
theorem p0 : (6053 / 200 : Rat) ≤ ((18177 / 100 : Rat) * (((24848000000 / 1 : Rat) + (24774000000 / 1 : Rat) + (24706000000 / 1 : Rat) + (24611000000 / 1 : Rat)) / 4) / (148520000000 / 1 : Rat)) ∧ ((18177 / 100 : Rat) * (((24848000000 / 1 : Rat) + (24774000000 / 1 : Rat) + (24706000000 / 1 : Rat) + (24611000000 / 1 : Rat)) / 4) / (148520000000 / 1 : Rat)) ≤ (1211 / 40 : Rat) := by decide +kernel
#print axioms Evidence.p0
theorem p1 : (12477 / 200 : Rat) ≤ ((18177 / 100 : Rat) * (((24848000000 / 1 : Rat) + (24774000000 / 1 : Rat) + (24706000000 / 1 : Rat) + (24611000000 / 1 : Rat)) / 4) / (72060000000 / 1 : Rat)) ∧ ((18177 / 100 : Rat) * (((24848000000 / 1 : Rat) + (24774000000 / 1 : Rat) + (24706000000 / 1 : Rat) + (24611000000 / 1 : Rat)) / 4) / (72060000000 / 1 : Rat)) ≤ (12479 / 200 : Rat) := by decide +kernel
#print axioms Evidence.p1
end Evidence
