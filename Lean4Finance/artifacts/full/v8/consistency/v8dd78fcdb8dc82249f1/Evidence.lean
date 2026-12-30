import Init
namespace Evidence
set_option maxHeartbeats 4000000
theorem p0 : ((14003545000 / 1 : Rat) ≤ (95444634828023807 / 6815744 : Rat) ∧ (95444634828023807 / 6815744 : Rat) ≤ (14003555000 / 1 : Rat)) := by decide +kernel
#print axioms Evidence.p0
theorem p1 : ((1973395000 / 1 : Rat) ≤ (3946790001 / 2 : Rat) ∧ (3946790001 / 2 : Rat) ≤ (1973405000 / 1 : Rat)) := by decide +kernel
#print axioms Evidence.p1
theorem p2 : ((1252795000 / 1 : Rat) ≤ (1252797138 / 1 : Rat) ∧ (1252797138 / 1 : Rat) ≤ (1252805000 / 1 : Rat)) := by decide +kernel
#print axioms Evidence.p2
theorem p3 : ((458135000 / 1 : Rat) ≤ (15012495346221 / 32768 : Rat) ∧ (15012495346221 / 32768 : Rat) ≤ (458145000 / 1 : Rat)) := by decide +kernel
#print axioms Evidence.p3
theorem p4 : ((17321305000 / 1 : Rat) ≤ (1190311272394194488279 / 68719476736 : Rat) ∧ (1190311272394194488279 / 68719476736 : Rat) ≤ (17321315000 / 1 : Rat)) := by decide +kernel
#print axioms Evidence.p4
theorem p5 : ((149 / 4000 : Rat) ≤ (4893 / 131072 : Rat) ∧ (4893 / 131072 : Rat) ≤ (747 / 20000 : Rat)) := by decide +kernel
#print axioms Evidence.p5
theorem p6 : ((12999 / 20000 : Rat) ≤ (2726283 / 4194304 : Rat) ∧ (2726283 / 4194304 : Rat) ≤ (13001 / 20000 : Rat)) := by decide +kernel
#print axioms Evidence.p6
theorem p7 : ((2838585000 / 1 : Rat) ≤ (2838585001 / 1 : Rat) ∧ (2838585001 / 1 : Rat) ≤ (2838595000 / 1 : Rat)) := by decide +kernel
#print axioms Evidence.p7
theorem p8 : ((35773045000 / 1 : Rat) ≤ (35773045001 / 1 : Rat) ∧ (35773045001 / 1 : Rat) ≤ (35773055000 / 1 : Rat)) := by decide +kernel
#print axioms Evidence.p8
theorem p9 : ((39 / 200 : Rat) ≤ (1631 / 8192 : Rat) ∧ (1631 / 8192 : Rat) ≤ (41 / 200 : Rat)) := by decide +kernel
#print axioms Evidence.p9
theorem p10 : ((2659 / 20000 : Rat) ≤ (2179 / 16384 : Rat) ∧ (2179 / 16384 : Rat) ≤ (2661 / 20000 : Rat)) := by decide +kernel
#print axioms Evidence.p10
theorem p11 : ((239325375000 / 1 : Rat) ≤ (239325375001 / 1 : Rat) ∧ (239325375001 / 1 : Rat) ≤ (239325385000 / 1 : Rat)) := by decide +kernel
#print axioms Evidence.p11
theorem p12 : ((1697 / 20000 : Rat) ≤ (711959 / 8388608 : Rat) ∧ (711959 / 8388608 : Rat) ≤ (1699 / 20000 : Rat)) := by decide +kernel
#print axioms Evidence.p12
theorem p13 : ((1697 / 20000 : Rat) ≤ (711959 / 8388608 : Rat) ∧ (711959 / 8388608 : Rat) ≤ (1699 / 20000 : Rat)) := by decide +kernel
#print axioms Evidence.p13
theorem p14 : ((97527444444461283 / 4194304 : Rat) = ((2726283 / 4194304 : Rat) * (35773045001 / 1 : Rat))) := by decide +kernel
#print axioms Evidence.p14
theorem p15 : ((1385377348333572525015 / 68719476736 : Rat) = ((97527444444461283 / 4194304 : Rat) * ((1 / 1 : Rat) - (2179 / 16384 : Rat)))) := by decide +kernel
#print axioms Evidence.p15
theorem p16 : ((56064151964205 / 32768 : Rat) = ((3946790001 / 2 : Rat) * ((1 / 1 : Rat) - (2179 / 16384 : Rat)))) := by decide +kernel
#print axioms Evidence.p16
theorem p17 : ((1190311272394194488279 / 68719476736 : Rat) = ((1385377348333572525015 / 68719476736 : Rat) - (2838585001 / 1 : Rat))) := by decide +kernel
#print axioms Evidence.p17
theorem p18 : ((15012495346221 / 32768 : Rat) = ((56064151964205 / 32768 : Rat) - (1252797138 / 1 : Rat))) := by decide +kernel
#print axioms Evidence.p18
theorem p19 : ((1631 / 8192 : Rat) ≠ 0 ∧ ((286333904484071421 / 109051904 : Rat) = (((4893 / 131072 : Rat) / (1631 / 8192 : Rat)) * (95444634828023807 / 6815744 : Rat)))) := by decide +kernel
#print axioms Evidence.p19
theorem p20 : ((95444634828023807 / 8388608 : Rat) = ((95444634828023807 / 6815744 : Rat) - (286333904484071421 / 109051904 : Rat))) := by decide +kernel
#print axioms Evidence.p20
theorem p21 : (((711959 / 8388608 : Rat) - (4893 / 131072 : Rat)) ≠ 0 ∧ ((239325375001 / 1 : Rat) = ((95444634828023807 / 8388608 : Rat) / ((711959 / 8388608 : Rat) - (4893 / 131072 : Rat))))) := by decide +kernel
#print axioms Evidence.p21
theorem p22 : ((711959 / 8388608 : Rat) = (711959 / 8388608 : Rat)) := by decide +kernel
#print axioms Evidence.p22
end Evidence
