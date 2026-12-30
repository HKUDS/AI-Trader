import Init
namespace Redemption
local notation "ℚ" => Rat
def capOf (adv : ℚ) (stress : ℚ) (participation : ℚ) : ℚ := ((adv * stress) * participation)
def netAfter (nav : ℚ) (paid : ℚ) (sold : ℚ) (fee : ℚ) : ℚ := ((nav - (sold * fee)) - paid)
def stockWeight (nav : ℚ) (eq : ℚ) (paid : ℚ) (sold : ℚ) (fee : ℚ) : ℚ := ((eq - sold) / (netAfter nav paid sold fee))
def cashAfter (cash : ℚ) (paid : ℚ) (sold : ℚ) (fee : ℚ) : ℚ := (((cash + sold) - (sold * fee)) - paid)
def initialRoom (nav : ℚ) (eq : ℚ) (paid : ℚ) (cap : ℚ) : ℚ := ((cap * (nav - paid)) - eq)
def cashBridge (openCash : ℚ) (proceeds : ℚ) (dividends : ℚ) (expenses : ℚ) (redemptions : ℚ) : ℚ := ((((openCash + proceeds) + dividends) - expenses) - redemptions)
def gapToCap (nav : ℚ) (eq : ℚ) (paid : ℚ) (sold : ℚ) (fee : ℚ) (cap : ℚ) : ℚ := ((eq - sold) - (cap * (netAfter nav paid sold fee)))
def room (nav : ℚ) (eq : ℚ) (paid : ℚ) (cap : ℚ) : ℚ := (((cap * (nav - paid)) - eq) / cap)
def nav : Rat := (1296 / 1 : Rat)
def stock : Rat := (1111 / 1 : Rat)
def cash : Rat := (185 / 1 : Rat)
def outflow : Rat := (100 / 1 : Rat)
def stockCapPct : Rat := (95 / 1 : Rat)
def feePct : Rat := (2 / 25 : Rat)
def stressPct : Rat := (50 / 1 : Rat)
def participationPct : Rat := (20 / 1 : Rat)
def ceiling := stockCapPct / 100
def charge := feePct / 100
def cumulative (day : Rat) := day * outflow
def weight (d s f : Rat) := stockWeight nav stock (cumulative d) s f
def boundary (d : Rat) := (stock - ceiling * (nav - cumulative d)) / (1 - ceiling * charge)
def withinBand (x lo hi : Rat) := decide (lo ≤ x ∧ x ≤ hi)
def inEvidenceWindow (released cutoff : Nat) := decide (released ≤ cutoff)
def dailyCap (adv : Rat) := capOf adv (stressPct / 100) (participationPct / 100)
def feasible (amount cashBefore : Rat) := decide (cashBefore ≥ amount ∧ stock ≤ ceiling * (nav - amount))
def strictRatio (x : Rat) := decide (65 / 100 ≤ x ∧ x ≤ ceiling)
def approxRatio (x y : Rat) := withinBand (x-y) (-2/1000) (2/1000)
theorem balanced : stock + cash = nav := by
  decide +kernel
#print axioms balanced
theorem fundableBeforeSettlement : feasible outflow cash = true ∧ cash - outflow ≥ (nav-outflow)*5/100 := by
  decide +kernel
#print axioms fundableBeforeSettlement
theorem advProduct : stressPct * participationPct / 100 = 10 := by
  decide +kernel
#print axioms advProduct
theorem reviewDates : inEvidenceWindow 20240430 20240712 = true ∧ inEvidenceWindow 20240715 20240712 = false ∧ inEvidenceWindow 20240715 20240816 = true := by
  decide +kernel
#print axioms reviewDates
theorem cashReconciliation : withinBand (cashBridge 400 433 (266/100) (35/100) 650 - cash) (-3) 3 = true ∧ 2000 - 650 - nav = 54 := by
  decide +kernel
#print axioms cashReconciliation
theorem cashRowSensitivity : withinBand (cashBridge 400 432 (266/100) (35/100) 650 - cash) (-3) 3 = true := by
  decide +kernel
#print axioms cashRowSensitivity
theorem cashWeight : withinBand (100 * weight 1 0 charge) (926/10) (932/10) = true := by
  decide +kernel
#print axioms cashWeight
theorem softNotHard : outflow > nav * 3/100 := by
  decide +kernel
#print axioms softNotHard
def draft := initialRoom nav stock outflow ceiling
def revised := room nav stock outflow ceiling
def headroomBand (x : Rat) := withinBand x 25 27
def reachesCap (x : Rat) := stock = ceiling * (nav - outflow - x)
theorem twoAnswersWithinBand : headroomBand draft = true ∧ headroomBand revised = true := by
  decide +kernel
#print axioms twoAnswersWithinBand
theorem constraintSeparation : draft = 126/5 ∧ revised = 504/19 ∧ ¬reachesCap draft ∧ reachesCap revised := by
  unfold reachesCap
  decide +kernel
#print axioms constraintSeparation
theorem roundedClaim : revised ≠ 265/10 ∧ withinBand revised (2645/100) (2655/100) = true := by
  decide +kernel
#print axioms roundedClaim
theorem redemptionProxy : outflow/nav < 10/100 := by
  decide +kernel
#print axioms redemptionProxy
theorem costBoundary2 : weight 2 (349 / 5 : Rat) 0 = ceiling ∧ strictRatio (weight 2 (349 / 5 : Rat) charge) = false ∧ approxRatio (weight 2 (349 / 5 : Rat) charge) ceiling = true := by
  decide +kernel
#print axioms costBoundary2
theorem repairBoundary2 : weight 2 (boundary 2) charge = ceiling ∧ boundary 2 > (349 / 5 : Rat) ∧ boundary 2 - (349 / 5 : Rat) < 2 ∧ cashAfter cash (cumulative 2) (boundary 2) charge = netAfter nav (cumulative 2) (boundary 2) charge * 5/100 := by
  decide +kernel
#print axioms repairBoundary2
theorem costBoundary3 : weight 3 (824 / 5 : Rat) 0 = ceiling ∧ strictRatio (weight 3 (824 / 5 : Rat) charge) = false ∧ approxRatio (weight 3 (824 / 5 : Rat) charge) ceiling = true := by
  decide +kernel
#print axioms costBoundary3
theorem repairBoundary3 : weight 3 (boundary 3) charge = ceiling ∧ boundary 3 > (824 / 5 : Rat) ∧ boundary 3 - (824 / 5 : Rat) < 2 ∧ cashAfter cash (cumulative 3) (boundary 3) charge = netAfter nav (cumulative 3) (boundary 3) charge * 5/100 := by
  decide +kernel
#print axioms repairBoundary3
def adv0 := (3586407807 / 2000000 : Rat)
def capacity0 := min (1020270307 / 12500000 : Rat) (dailyCap adv0)
theorem checkAdv0 : withinBand (adv0 / (1793 / 1 : Rat)) (97/100) (103/100) = true ∧ capacity0 = (1020270307 / 12500000 : Rat) := by
  decide +kernel
#print axioms checkAdv0
def adv1 := (6435260269 / 12000000 : Rat)
def capacity1 := min (3821086347 / 50000000 : Rat) (dailyCap adv1)
theorem checkAdv1 : withinBand (adv1 / (536 / 1 : Rat)) (97/100) (103/100) = true ∧ capacity1 = (6435260269 / 120000000 : Rat) := by
  decide +kernel
#print axioms checkAdv1
def adv2 := (942705973 / 1000000 : Rat)
def capacity2 := min (1093202201 / 12500000 : Rat) (dailyCap adv2)
theorem checkAdv2 : withinBand (adv2 / (943 / 1 : Rat)) (97/100) (103/100) = true ∧ capacity2 = (1093202201 / 12500000 : Rat) := by
  decide +kernel
#print axioms checkAdv2
def adv3 := (4718447843 / 4000000 : Rat)
def capacity3 := min (4891143471 / 50000000 : Rat) (dailyCap adv3)
theorem checkAdv3 : withinBand (adv3 / (1180 / 1 : Rat)) (97/100) (103/100) = true ∧ capacity3 = (4891143471 / 50000000 : Rat) := by
  decide +kernel
#print axioms checkAdv3
def adv4 := (37366595197 / 12000000 : Rat)
def capacity4 := min (1298528013 / 12500000 : Rat) (dailyCap adv4)
theorem checkAdv4 : withinBand (adv4 / (3114 / 1 : Rat)) (97/100) (103/100) = true ∧ capacity4 = (1298528013 / 12500000 : Rat) := by
  decide +kernel
#print axioms checkAdv4
theorem volume4 : withinBand ((1652373543 / 500000 : Rat) / adv4 / (53 / 50 : Rat)) (95/100) (105/100) = true := by
  decide +kernel
#print axioms volume4
def adv7 := (682302317 / 1200000 : Rat)
def capacity7 := min (1451698211 / 20000000 : Rat) (dailyCap adv7)
theorem checkAdv7 : withinBand (adv7 / (569 / 1 : Rat)) (97/100) (103/100) = true ∧ capacity7 = (682302317 / 12000000 : Rat) := by
  decide +kernel
#print axioms checkAdv7
def adv8 := (41837713 / 2400000 : Rat)
def capacity8 := min (1940902803 / 100000000 : Rat) (dailyCap adv8)
theorem checkAdv8 : withinBand (adv8 / (17 / 1 : Rat)) (97/100) (103/100) = true ∧ capacity8 = (41837713 / 24000000 : Rat) := by
  decide +kernel
#print axioms checkAdv8
theorem residualInsufficient : capacity8 < outflow := by
  decide +kernel
#print axioms residualInsufficient
def adv9 := (1680325663 / 6000000 : Rat)
def capacity9 := min (3574341221 / 100000000 : Rat) (dailyCap adv9)
theorem checkAdv9 : withinBand (adv9 / (280 / 1 : Rat)) (97/100) (103/100) = true ∧ capacity9 = (1680325663 / 60000000 : Rat) := by
  decide +kernel
#print axioms checkAdv9
def adv10 := (4414730629 / 2400000 : Rat)
def capacity10 := min (4791714 / 78125 : Rat) (dailyCap adv10)
theorem checkAdv10 : withinBand (adv10 / (1839 / 1 : Rat)) (97/100) (103/100) = true ∧ capacity10 = (4791714 / 78125 : Rat) := by
  decide +kernel
#print axioms checkAdv10
theorem volume10 : withinBand ((1548297773 / 1000000 : Rat) / adv10 / (21 / 25 : Rat)) (95/100) (105/100) = true := by
  decide +kernel
#print axioms volume10
def adv11 := (38406044551 / 12000000 : Rat)
def capacity11 := min (3862803087 / 50000000 : Rat) (dailyCap adv11)
theorem checkAdv11 : withinBand (adv11 / (3201 / 1 : Rat)) (97/100) (103/100) = true ∧ capacity11 = (3862803087 / 50000000 : Rat) := by
  decide +kernel
#print axioms checkAdv11
def adv12 := (4886013121 / 12000000 : Rat)
def capacity12 := min (100959453 / 1562500 : Rat) (dailyCap adv12)
theorem checkAdv12 : withinBand (adv12 / (407 / 1 : Rat)) (97/100) (103/100) = true ∧ capacity12 = (4886013121 / 120000000 : Rat) := by
  decide +kernel
#print axioms checkAdv12
def adv13 := (14547726947 / 6000000 : Rat)
def capacity13 := min (238244493 / 2500000 : Rat) (dailyCap adv13)
theorem checkAdv13 : withinBand (adv13 / (2425 / 1 : Rat)) (97/100) (103/100) = true ∧ capacity13 = (238244493 / 2500000 : Rat) := by
  decide +kernel
#print axioms checkAdv13
theorem volume13 : withinBand ((2506923871 / 1000000 : Rat) / adv13 / (103 / 100 : Rat)) (95/100) (105/100) = true := by
  decide +kernel
#print axioms volume13
def adv15 := (3991863223 / 3000000 : Rat)
def capacity15 := min (150886967 / 2000000 : Rat) (dailyCap adv15)
theorem checkAdv15 : withinBand (adv15 / (1331 / 1 : Rat)) (97/100) (103/100) = true ∧ capacity15 = (150886967 / 2000000 : Rat) := by
  decide +kernel
#print axioms checkAdv15
def adv16 := (5341937833 / 6000000 : Rat)
def capacity16 := min (2721348151 / 25000000 : Rat) (dailyCap adv16)
theorem checkAdv16 : withinBand (adv16 / (890 / 1 : Rat)) (97/100) (103/100) = true ∧ capacity16 = (5341937833 / 60000000 : Rat) := by
  decide +kernel
#print axioms checkAdv16
theorem volume16 : withinBand ((721759991 / 1000000 : Rat) / adv16 / (81 / 100 : Rat)) (95/100) (105/100) = true := by
  decide +kernel
#print axioms volume16
def adv18 := (18315781 / 16000 : Rat)
def capacity18 := min (668062577 / 12500000 : Rat) (dailyCap adv18)
theorem checkAdv18 : withinBand (adv18 / (1145 / 1 : Rat)) (97/100) (103/100) = true ∧ capacity18 = (668062577 / 12500000 : Rat) := by
  decide +kernel
#print axioms checkAdv18
def tierCapacity := capacity0 + capacity3 + capacity7 + capacity9 + capacity12 + capacity18
theorem tierCapacitySufficient : tierCapacity > outflow ∧ tierCapacity * (1 - charge) > outflow := by
  decide +kernel
#print axioms tierCapacitySufficient
theorem marketTurnover : withinBand ((118827 / 200 : Rat) / 594) (95/100) (105/100) = true := by
  decide +kernel
#print axioms marketTurnover
def brief : List String := ["R02", "R06a"]
def briefWeights : List (String × Nat) := [("G04", 1), ("R06a", 1), ("R01", 1), ("R02", 5), ("R03", 1), ("R04", 5), ("R05a", 3), ("R05b", 3), ("R06b", 5), ("R06c", 5), ("R07", 1), ("R09a", 3), ("R09b", 5), ("R11", 1), ("R12", 5), ("R13", 5), ("R14", 5), ("R15", 5), ("R16", 3), ("S15", 1)]
def detail : List String := ["R05b", "R09b", "R14"]
def detailWeights : List (String × Nat) := [("G04", 1), ("R06a", 1), ("R01", 1), ("R02", 5), ("R03", 1), ("R04", 5), ("R05a", 3), ("R05b", 3), ("R06b", 5), ("R06c", 5), ("R07", 1), ("R09a", 3), ("R09b", 5), ("R11", 1), ("R12", 5), ("R13", 5), ("R14", 5), ("R15", 5), ("R16", 3), ("S15", 1)]
abbrev Vote := String → Bool
def passGates (gs : List String) (p : Vote) := gs.all p
def live (na : Vote) (xs : List (String × Nat)) := xs.filter fun x => !(na x.1)
def total (xs : List (String × Nat)) := (xs.map Prod.snd).sum
def points (xs : List (String × Nat)) (p : Vote) := total (xs.filter fun x => p x.1)
def raw (xs : List (String × Nat)) (p na : Vote) : Rat :=
  (points (live na xs) p : Rat) / (total (live na xs) : Rat)
def gated (gs : List String) (p : Vote) (r : Rat) := if passGates gs p then r else 0
def admissible (gs : List String) (na : Vote) :=
  gs.all (fun g => !(na g)) && decide (total (live na briefWeights) > 0)
def score (gs : List String) (p na : Vote) : Option Rat :=
  if admissible gs na then some (gated gs p (raw briefWeights p na)) else none
def exemption (blockUsed : Bool) : Vote := fun i => !blockUsed && (i == "S15")
def mean3 (x y z : Rat) := (x+y+z)/3
def perJudge (gs : List String) (x y z : Vote) (na : Vote) :=
  mean3 (gated gs x (raw briefWeights x na)) (gated gs y (raw briefWeights y na)) (gated gs z (raw briefWeights z na))
theorem sharedWeights : briefWeights = detailWeights ∧ briefWeights.length = 20 ∧ total briefWeights = 64 := by
  decide +kernel
#print axioms sharedWeights
theorem rawEqual : ∀ p na, raw briefWeights p na = raw detailWeights p na := by
  intro p na
  rfl
#print axioms rawEqual
theorem denominators : total (live (exemption true) briefWeights) = 64 ∧ total (live (exemption false) briefWeights) = 63 := by
  decide +kernel
#print axioms denominators
theorem noGateNA : ∀ useBlock, admissible brief (exemption useBlock) = true ∧ admissible detail (exemption useBlock) = true := by
  intro useBlock
  cases useBlock <;>
    decide +kernel
#print axioms noGateNA
theorem gateDisjoint : brief.all (fun i => !detail.contains i) = true := by
  decide +kernel
#print axioms gateDisjoint
theorem nonEquivalent : ¬ ∀ p, passGates brief p = passGates detail p := by
  intro h
  have hne : ¬ (passGates brief (fun i => brief.contains i) = passGates detail (fun i => brief.contains i)) := by decide +kernel
  exact hne (h (fun i => brief.contains i))
#print axioms nonEquivalent
theorem differenceIff : ∀ (p : Vote) (r : Rat), gated brief p r ≠ gated detail p r ↔ r ≠ 0 ∧ passGates brief p ≠ passGates detail p := by
  intro p r
  cases hB : passGates brief p <;>
    cases hD : passGates detail p <;>
      simp [gated, hB, hD, ne_comm]
#print axioms differenceIff
theorem vetoOnlyOneJudge : ∀ (g : List String) (a b c : Vote) (na : Vote), passGates g a = false → perJudge g a b c na = mean3 0 (gated g b (raw briefWeights b na)) (gated g c (raw briefWeights c na)) := by
  intro g a b c na h
  simp [perJudge, gated, h]
#print axioms vetoOnlyOneJudge
end Redemption
