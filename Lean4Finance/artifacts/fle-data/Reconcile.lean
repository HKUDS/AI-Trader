import Init
namespace Reconcile
def soldLower : Rat := (((15424413 / 1 : Rat) - 1/2) + ((14577414 / 1 : Rat) - 1/2) + ((12437111 / 1 : Rat) - 1/2) + ((14171519 / 1 : Rat) - 1/2) + ((16693647 / 1 : Rat) - 1/2) + ((12257204 / 1 : Rat) - 1/2) + ((17597830 / 1 : Rat) - 1/2) + ((15889897 / 1 : Rat) - 1/2) + ((12849347 / 1 : Rat) - 1/2) + ((11972296 / 1 : Rat) - 1/2) + ((12270316 / 1 : Rat) - 1/2) + ((14080985 / 1 : Rat) - 1/2) + ((18825263 / 1 : Rat) - 1/2) + ((18352216 / 1 : Rat) - 1/2) + ((17722657 / 1 : Rat) - 1/2) + ((17035151 / 1 : Rat) - 1/2) + ((16456342 / 1 : Rat) - 1/2) + ((15635399 / 1 : Rat) - 1/2) + ((14498364 / 1 : Rat) - 1/2) + ((14062666 / 1 : Rat) - 1/2) + ((12407691 / 1 : Rat) - 1/2) + ((13135480 / 1 : Rat) - 1/2) + ((23080796 / 1 : Rat) - 1/2) + ((30142159 / 1 : Rat) - 1/2) + ((16659644 / 1 : Rat) - 1/2)) / 10
def sharesLower : Rat := ((((15424413 / 1 : Rat) - 1/2)/10)/(792 / 25 : Rat) - 100) + ((((14577414 / 1 : Rat) - 1/2)/10)/(3123 / 100 : Rat) - 100) + ((((12437111 / 1 : Rat) - 1/2)/10)/(125 / 4 : Rat) - 100) + ((((14171519 / 1 : Rat) - 1/2)/10)/(773 / 25 : Rat) - 100) + ((((16693647 / 1 : Rat) - 1/2)/10)/(125 / 4 : Rat) - 100) + ((((12257204 / 1 : Rat) - 1/2)/10)/(781 / 25 : Rat) - 100) + ((((17597830 / 1 : Rat) - 1/2)/10)/(776 / 25 : Rat) - 100) + ((((15889897 / 1 : Rat) - 1/2)/10)/(3001 / 100 : Rat) - 100) + ((((12849347 / 1 : Rat) - 1/2)/10)/(2959 / 100 : Rat) - 100) + ((((11972296 / 1 : Rat) - 1/2)/10)/(2989 / 100 : Rat) - 100) + ((((12270316 / 1 : Rat) - 1/2)/10)/(2983 / 100 : Rat) - 100) + ((((14080985 / 1 : Rat) - 1/2)/10)/(2943 / 100 : Rat) - 100) + ((((18825263 / 1 : Rat) - 1/2)/10)/(3021 / 100 : Rat) - 100) + ((((18352216 / 1 : Rat) - 1/2)/10)/(1531 / 50 : Rat) - 100) + ((((17722657 / 1 : Rat) - 1/2)/10)/(61 / 2 : Rat) - 100) + ((((17035151 / 1 : Rat) - 1/2)/10)/(752 / 25 : Rat) - 100) + ((((16456342 / 1 : Rat) - 1/2)/10)/(599 / 20 : Rat) - 100) + ((((15635399 / 1 : Rat) - 1/2)/10)/(3043 / 100 : Rat) - 100) + ((((14498364 / 1 : Rat) - 1/2)/10)/(3027 / 100 : Rat) - 100) + ((((14062666 / 1 : Rat) - 1/2)/10)/(152 / 5 : Rat) - 100) + ((((12407691 / 1 : Rat) - 1/2)/10)/(2997 / 100 : Rat) - 100) + ((((13135480 / 1 : Rat) - 1/2)/10)/(151 / 5 : Rat) - 100) + ((((23080796 / 1 : Rat) - 1/2)/10)/(613 / 20 : Rat) - 100) + ((((30142159 / 1 : Rat) - 1/2)/10)/(781 / 25 : Rat) - 100) + ((((16659644 / 1 : Rat) - 1/2)/10)/(3097 / 100 : Rat) - 100)
def navCandidate : Rat := (129649625259 / 100 : Rat)
theorem amount_disjoint : soldLower > 38500000 := by decide +kernel
#print axioms amount_disjoint
theorem net_sale_disjoint : soldLower * (1 - 8/10000) > 38500000 := by decide +kernel
#print axioms net_sale_disjoint
theorem quantity_disjoint : sharesLower > (60500000 : Rat) / (3142/100) - 636153 := by decide +kernel
#print axioms quantity_disjoint
theorem sum_overlap : (432 - 7/2 : Rat) ≤ 433 ∧ (433 : Rat) ≤ 432 + 7/2 := by decide +kernel
#print axioms sum_overlap
theorem bridge_and_nav : (400000000 + 433000000 + 2660000 - 350000 - 650000000 : Rat) + (111118625259 / 100 : Rat) = navCandidate ∧ (1295500000 : Rat) < navCandidate ∧ navCandidate < 1296500000 := by decide +kernel
#print axioms bridge_and_nav
theorem weight0 : (801 / 10000 : Rat) - 1/20000 < (2597056026 / 25 : Rat) / navCandidate ∧ (2597056026 / 25 : Rat) / navCandidate < (801 / 10000 : Rat) + 1/20000 := by decide +kernel
#print axioms weight0
theorem weight1 : (147 / 2000 : Rat) - 1/20000 < (476488986 / 5 : Rat) / navCandidate ∧ (476488986 / 5 : Rat) / navCandidate < (147 / 2000 : Rat) + 1/20000 := by decide +kernel
#print axioms weight1
theorem weight2 : (149 / 2500 : Rat) - 1/20000 < (3862803087 / 50 : Rat) / navCandidate ∧ (3862803087 / 50 : Rat) / navCandidate < (149 / 2500 : Rat) + 1/20000 := by decide +kernel
#print axioms weight2
theorem weight3 : (291 / 5000 : Rat) - 1/20000 < (150886967 / 2 : Rat) / navCandidate ∧ (150886967 / 2 : Rat) / navCandidate < (291 / 5000 : Rat) + 1/20000 := by decide +kernel
#print axioms weight3
theorem weight4 : (473 / 10000 : Rat) - 1/20000 < (306669696 / 5 : Rat) / navCandidate ∧ (306669696 / 5 : Rat) / navCandidate < (473 / 10000 : Rat) + 1/20000 := by decide +kernel
#print axioms weight4
theorem weight5 : (27 / 400 : Rat) - 1/20000 < (2186404402 / 25 : Rat) / navCandidate ∧ (2186404402 / 25 : Rat) / navCandidate < (27 / 400 : Rat) + 1/20000 := by decide +kernel
#print axioms weight5
theorem weight6 : (589 / 10000 : Rat) - 1/20000 < (3821086347 / 50 : Rat) / navCandidate ∧ (3821086347 / 50 : Rat) / navCandidate < (589 / 10000 : Rat) + 1/20000 := by decide +kernel
#print axioms weight6
theorem weight7 : (21 / 250 : Rat) - 1/20000 < (2721348151 / 25 : Rat) / navCandidate ∧ (2721348151 / 25 : Rat) / navCandidate < (21 / 250 : Rat) + 1/20000 := by decide +kernel
#print axioms weight7
theorem weight8 : (7 / 125 : Rat) - 1/20000 < (1451698211 / 20 : Rat) / navCandidate ∧ (1451698211 / 20 : Rat) / navCandidate < (7 / 125 : Rat) + 1/20000 := by decide +kernel
#print axioms weight8
theorem weight9 : (63 / 1000 : Rat) - 1/20000 < (2040540614 / 25 : Rat) / navCandidate ∧ (2040540614 / 25 : Rat) / navCandidate < (63 / 1000 : Rat) + 1/20000 := by decide +kernel
#print axioms weight9
theorem weight10 : (69 / 2500 : Rat) - 1/20000 < (3574341221 / 100 : Rat) / navCandidate ∧ (3574341221 / 100 : Rat) / navCandidate < (69 / 2500 : Rat) + 1/20000 := by decide +kernel
#print axioms weight10
theorem weight11 : (103 / 2500 : Rat) - 1/20000 < (1336125154 / 25 : Rat) / navCandidate ∧ (1336125154 / 25 : Rat) / navCandidate < (103 / 2500 : Rat) + 1/20000 := by decide +kernel
#print axioms weight11
theorem weight12 : (249 / 5000 : Rat) - 1/20000 < (1615351248 / 25 : Rat) / navCandidate ∧ (1615351248 / 25 : Rat) / navCandidate < (249 / 5000 : Rat) + 1/20000 := by decide +kernel
#print axioms weight12
theorem weight13 : (151 / 2000 : Rat) - 1/20000 < (4891143471 / 50 : Rat) / navCandidate ∧ (4891143471 / 50 : Rat) / navCandidate < (151 / 2000 : Rat) + 1/20000 := by decide +kernel
#print axioms weight13
theorem weight15 : (3 / 200 : Rat) - 1/20000 < (1940902803 / 100 : Rat) / navCandidate ∧ (1940902803 / 100 : Rat) / navCandidate < (3 / 200 : Rat) + 1/20000 := by decide +kernel
#print axioms weight15
end Reconcile
