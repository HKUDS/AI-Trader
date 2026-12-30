import ResearchCore.SourceAudit
open ResearchCore.SourceAudit
namespace Probe
theorem row0 : Feasible ⟨(60922/1 : ℚ),(130497/1 : ℚ),(1071/500 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(60922/1 : ℚ),(130497/1 : ℚ),(130497/60922 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row0
theorem row1 : Feasible ⟨(130497/1 : ℚ),(215938/1 : ℚ),(331/200 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(130497/1 : ℚ),(215938/1 : ℚ),(215938/130497 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row1
theorem row2 : MinimalConflict ⟨(215938/1 : ℚ),(392144/1 : ℚ),(453/250 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms row2
theorem row3 : Feasible ⟨(44958/1 : ℚ),(98505/1 : ℚ),(2191/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(44958/1 : ℚ),(98505/1 : ℚ),(32835/14986 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row3
theorem row4 : Feasible ⟨(98505/1 : ℚ),(153994/1 : ℚ),(1563/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(98505/1 : ℚ),(153994/1 : ℚ),(153994/98505 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row4
theorem row5 : MinimalConflict ⟨(153994/1 : ℚ),(294571/1 : ℚ),(473/250 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms row5
theorem row6 : Feasible ⟨(38642/1 : ℚ),(88652/1 : ℚ),(1147/500 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(38642/1 : ℚ),(88652/1 : ℚ),(44326/19321 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row6
theorem row7 : Feasible ⟨(88652/1 : ℚ),(140141/1 : ℚ),(1581/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(88652/1 : ℚ),(140141/1 : ℚ),(140141/88652 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row7
theorem row8 : MinimalConflict ⟨(140141/1 : ℚ),(263636/1 : ℚ),(469/250 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms row8
theorem row9 : Feasible ⟨(32312/1 : ℚ),(74266/1 : ℚ),(1149/500 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(32312/1 : ℚ),(74266/1 : ℚ),(37133/16156 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row9
theorem row10 : Feasible ⟨(74266/1 : ℚ),(116996/1 : ℚ),(63/40 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(74266/1 : ℚ),(116996/1 : ℚ),(58498/37133 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row10
theorem row11 : MinimalConflict ⟨(116996/1 : ℚ),(217170/1 : ℚ),(37/20 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms row11
theorem row12 : Feasible ⟨(27021/1 : ℚ),(60853/1 : ℚ),(563/250 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(27021/1 : ℚ),(60853/1 : ℚ),(60853/27021 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row12
theorem row13 : Feasible ⟨(60853/1 : ℚ),(96677/1 : ℚ),(1589/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(60853/1 : ℚ),(96677/1 : ℚ),(96677/60853 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row13
theorem row14 : MinimalConflict ⟨(96677/1 : ℚ),(197713/1 : ℚ),(511/250 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms row14
theorem row15 : Feasible ⟨(1068/1 : ℚ),(3236/1 : ℚ),(303/100 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(39220320000/36723599 : ℚ),(3236/1 : ℚ),(36723599/12120000 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row15
theorem row16 : Feasible ⟨(3236/1 : ℚ),(6042/1 : ℚ),(1867/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(3236/1 : ℚ),(6042/1 : ℚ),(3021/1618 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row16
theorem row17 : MinimalConflict ⟨(6042/1 : ℚ),(8391/1 : ℚ),(691/500 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms row17
theorem row18 : Feasible ⟨(60922/1 : ℚ),(38642/1 : ℚ),(317/500 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(60922/1 : ℚ),(38642/1 : ℚ),(19321/30461 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row18
theorem row19 : Feasible ⟨(130497/1 : ℚ),(88652/1 : ℚ),(679/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(130497/1 : ℚ),(88652/1 : ℚ),(88652/130497 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row19
theorem row20 : Feasible ⟨(215938/1 : ℚ),(140141/1 : ℚ),(649/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(215938/1 : ℚ),(140141/1 : ℚ),(140141/215938 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row20
theorem row21 : MinimalConflict ⟨(392144/1 : ℚ),(263636/1 : ℚ),(67/100 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms row21
theorem row22 : Feasible ⟨(60922/1 : ℚ),(32312/1 : ℚ),(53/100 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(60922/1 : ℚ),(32312/1 : ℚ),(16156/30461 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row22
theorem row23 : Feasible ⟨(130497/1 : ℚ),(74266/1 : ℚ),(569/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(130497/1 : ℚ),(74266/1 : ℚ),(74266/130497 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row23
theorem row24 : Feasible ⟨(215938/1 : ℚ),(116996/1 : ℚ),(271/500 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  exact ⟨(215938/1 : ℚ),(116996/1 : ℚ),(58498/107969 : ℚ), by unfold InBox inside; decide +kernel, by decide +kernel⟩
#print axioms row24
theorem row25 : MinimalConflict ⟨(392144/1 : ℚ),(217170/1 : ℚ),(553/1000 : ℚ),(1/2 : ℚ),(1/2 : ℚ),(1/2000 : ℚ)⟩ := by
  apply separated <;> decide +kernel
#print axioms row25
theorem large : Forced (fun d => 0 ≤ d) (Clears (21951/100 : ℚ) (250/1 : ℚ) (10/1 : ℚ)) := by
  apply dividend_floor; decide +kernel
#print axioms large
theorem smallDividendIff : ∀ d : ℚ, Clears (21951/100 : ℚ) (250/1 : ℚ) (15/1 : ℚ) d ↔ (4873/2000 : ℚ) < d := by
  intro d; unfold Clears; constructor <;> intro h <;> linarith
#print axioms smallDividendIff
theorem timing : (20260521 : Nat) ≤ 20260525 := by
  decide
#print axioms timing
end Probe
