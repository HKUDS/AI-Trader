import Init
namespace Evidence
set_option maxHeartbeats 4000000
theorem p0 : (313 / 2 : Rat) ≤ (14943 / 100 : Rat) * (3841 / 100 : Rat) / (1829 / 50 : Rat) ∧ (14943 / 100 : Rat) * (3841 / 100 : Rat) / (1829 / 50 : Rat) ≤ (315 / 2 : Rat) := by decide +kernel
#print axioms Evidence.p0
end Evidence
