import Init
namespace Evidence
set_option maxHeartbeats 4000000
theorem p0 : (365 / 2 : Rat) * (257 / 200 : Rat) * (257 / 200 : Rat) > (499 / 2 : Rat) := by decide +kernel
#print axioms Evidence.p0
end Evidence
