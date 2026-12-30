import Init
namespace Evidence
set_option maxHeartbeats 4000000
theorem p0 : ((72055000000 / 1 : Rat) ≤ (72057624930 / 1 : Rat) ∧ (72057624930 / 1 : Rat) ≤ (72065000000 / 1 : Rat)) := by decide +kernel
#print axioms Evidence.p0
theorem p1 : ((4432500000000 / 1 : Rat) ≤ (4432500000001 / 1 : Rat) ∧ (4432500000001 / 1 : Rat) ≤ (4433500000000 / 1 : Rat)) := by decide +kernel
#print axioms Evidence.p1
theorem p2 : ((12477 / 200 : Rat) ≤ (149867850250 / 2401920831 : Rat) ∧ (149867850250 / 2401920831 : Rat) ≤ (12479 / 200 : Rat)) := by decide +kernel
#print axioms Evidence.p2
theorem p3 : ((6053 / 200 : Rat) ≤ (4496035507500 / 148515000001 : Rat) ∧ (4496035507500 / 148515000001 : Rat) ≤ (1211 / 40 : Rat)) := by decide +kernel
#print axioms Evidence.p3
theorem p4 : ((148515000000 / 1 : Rat) ≤ (148515000001 / 1 : Rat) ∧ (148515000001 / 1 : Rat) ≤ (148525000000 / 1 : Rat)) := by decide +kernel
#print axioms Evidence.p4
theorem p5 : ((148515000001 / 1 : Rat) > 0 ∧ (4496035507500 / 148515000001 : Rat) * (148515000001 / 1 : Rat) = (4496035507500 / 1 : Rat)) := by decide +kernel
#print axioms Evidence.p5
theorem p6 : ((72057624930 / 1 : Rat) > 0 ∧ (149867850250 / 2401920831 : Rat) * (72057624930 / 1 : Rat) = (4496035507500 / 1 : Rat)) := by decide +kernel
#print axioms Evidence.p6
end Evidence
