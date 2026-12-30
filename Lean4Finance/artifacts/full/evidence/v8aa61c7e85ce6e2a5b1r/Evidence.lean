import Init
namespace Evidence
set_option maxHeartbeats 4000000
theorem p0 : (280283 / 2 : Rat) * 100 > (1239 / 20 : Rat) * (431877 / 2 : Rat) := by decide +kernel
#print axioms Evidence.p0
theorem p1 : (467427 / 2 : Rat) * 100 > (1101 / 20 : Rat) * (848307 / 2 : Rat) := by decide +kernel
#print axioms Evidence.p1
theorem p2 : (563681 / 2 : Rat) * 100 < (1329 / 20 : Rat) * (848305 / 2 : Rat) := by decide +kernel
#print axioms Evidence.p2
theorem p3 : (795183 / 2 : Rat) * 100 < (217 / 4 : Rat) * (1467865 / 2 : Rat) := by decide +kernel
#print axioms Evidence.p3
theorem p4 : (957125 / 2 : Rat) * 100 < (263 / 4 : Rat) * (1467865 / 2 : Rat) := by decide +kernel
#print axioms Evidence.p4
end Evidence
