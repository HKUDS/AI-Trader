import ResearchCore.SourceAudit
open ResearchCore.SourceAudit
namespace Probe
theorem row0 : Feasible ⟨(60922/1 : ℚ),(130497/1 : ℚ),(1071/500 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(60922/1 : ℚ),(130497/1 : ℚ),(130497/60922 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row0
theorem row1 : Feasible ⟨(130497/1 : ℚ),(215938/1 : ℚ),(331/200 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(130497/1 : ℚ),(215938/1 : ℚ),(215938/130497 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row1
theorem row2 : Feasible ⟨(215938/1 : ℚ),(424153/1 : ℚ),(491/250 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(215938/1 : ℚ),(424153/1 : ℚ),(424153/215938 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row2
theorem row3 : Feasible ⟨(424153/1 : ℚ),(733933/1 : ℚ),(173/100 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(424153/1 : ℚ),(733933/1 : ℚ),(733933/424153 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row3
theorem row4 : Feasible ⟨(44958/1 : ℚ),(98505/1 : ℚ),(2191/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(44958/1 : ℚ),(98505/1 : ℚ),(32835/14986 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row4
theorem row5 : Feasible ⟨(98505/1 : ℚ),(153994/1 : ℚ),(1563/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(98505/1 : ℚ),(153994/1 : ℚ),(153994/98505 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row5
theorem row6 : MinimalConflict ⟨(153994/1 : ℚ),(313347/1 : ℚ),(507/250 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms row6
theorem row7 : MinimalConflict ⟨(313347/1 : ℚ),(530365/1 : ℚ),(423/250 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms row7
theorem row8 : Feasible ⟨(38642/1 : ℚ),(88652/1 : ℚ),(1147/500 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(38642/1 : ℚ),(88652/1 : ℚ),(44326/19321 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row8
theorem row9 : MinimalConflict ⟨(88652/1 : ℚ),(140142/1 : ℚ),(1509/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms row9
theorem row10 : MinimalConflict ⟨(140142/1 : ℚ),(281840/1 : ℚ),(101/50 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms row10
theorem row11 : Feasible ⟨(281840/1 : ℚ),(478562/1 : ℚ),(849/500 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(281840/1 : ℚ),(478562/1 : ℚ),(239281/140920 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row11
theorem row12 : Feasible ⟨(32312/1 : ℚ),(74266/1 : ℚ),(1149/500 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(32312/1 : ℚ),(74266/1 : ℚ),(37133/16156 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row12
theorem row13 : Feasible ⟨(74266/1 : ℚ),(116996/1 : ℚ),(63/40 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(74266/1 : ℚ),(116996/1 : ℚ),(58498/37133 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row13
theorem row14 : MinimalConflict ⟨(116996/1 : ℚ),(233714/1 : ℚ),(199/100 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms row14
theorem row15 : MinimalConflict ⟨(233714/1 : ℚ),(397591/1 : ℚ),(851/500 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms row15
theorem row16 : Feasible ⟨(27023/1 : ℚ),(60855/1 : ℚ),(563/250 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(27023/1 : ℚ),(60855/1 : ℚ),(60855/27023 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row16
theorem row17 : Feasible ⟨(60855/1 : ℚ),(96677/1 : ℚ),(1589/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(60855/1 : ℚ),(96677/1 : ℚ),(96677/60855 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row17
theorem row18 : MinimalConflict ⟨(96677/1 : ℚ),(181115/1 : ℚ),(1883/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms row18
theorem row19 : MinimalConflict ⟨(181115/1 : ℚ),(342345/1 : ℚ),(237/125 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms row19
theorem row20 : MinimalConflict ⟨(1069/1 : ℚ),(3236/1 : ℚ),(303/100 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms row20
theorem row21 : Feasible ⟨(3236/1 : ℚ),(6042/1 : ℚ),(1867/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(3236/1 : ℚ),(6042/1 : ℚ),(3021/1618 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row21
theorem row22 : MinimalConflict ⟨(6042/1 : ℚ),(12285/1 : ℚ),(2037/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms row22
theorem row23 : MinimalConflict ⟨(12285/1 : ℚ),(15805/1 : ℚ),(1301/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms row23
theorem row24 : Feasible ⟨(60922/1 : ℚ),(38642/1 : ℚ),(317/500 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(60922/1 : ℚ),(38642/1 : ℚ),(19321/30461 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row24
theorem row25 : Feasible ⟨(130497/1 : ℚ),(88652/1 : ℚ),(679/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(130497/1 : ℚ),(88652/1 : ℚ),(88652/130497 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row25
theorem row26 : MinimalConflict ⟨(215938/1 : ℚ),(140142/1 : ℚ),(619/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms row26
theorem row27 : MinimalConflict ⟨(424153/1 : ℚ),(281840/1 : ℚ),(133/200 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms row27
theorem row28 : MinimalConflict ⟨(733933/1 : ℚ),(478562/1 : ℚ),(329/500 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms row28
theorem row29 : Feasible ⟨(60922/1 : ℚ),(32312/1 : ℚ),(53/100 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(60922/1 : ℚ),(32312/1 : ℚ),(16156/30461 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row29
theorem row30 : Feasible ⟨(130497/1 : ℚ),(74266/1 : ℚ),(569/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(130497/1 : ℚ),(74266/1 : ℚ),(74266/130497 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row30
theorem row31 : Feasible ⟨(215938/1 : ℚ),(116996/1 : ℚ),(271/500 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(215938/1 : ℚ),(116996/1 : ℚ),(58498/107969 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row31
theorem row32 : MinimalConflict ⟨(424153/1 : ℚ),(233714/1 : ℚ),(11/20 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms row32
theorem row33 : MinimalConflict ⟨(733933/1 : ℚ),(397591/1 : ℚ),(543/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms row33
theorem large : Forced (fun d => 0 ≤ d) (Clears (12553/100 : ℚ) (200/1 : ℚ) (10/1 : ℚ)) := by
  apply dividend_floor; decide +kernel
#print axioms large
theorem small : Forced (fun d => 0 ≤ d) (Clears (12553/100 : ℚ) (200/1 : ℚ) (15/1 : ℚ)) := by
  apply dividend_floor; decide +kernel
#print axioms small
theorem timing : (20261120 : Nat) > 20261118 := by
  decide
#print axioms timing
end Probe
