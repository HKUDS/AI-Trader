import Init
namespace Findings
set_option maxRecDepth 4096
set_option maxHeartbeats 1600000
-- Both industry tables B9 vs 2021 production p14, 0.01 t
theorem output_gap : (5647225 : Int) - 5200000 = 447225 ∧ (5200000 : Int) + 50000 < 5647225 ∧ (5200000 : Int) + 100000 < 5647225 := by decide +kernel
#print axioms output_gap
-- 2023 report p5, FY2021 both rows in cents
theorem change_both : (5246014437816 : Int) - 5243550662216 = 2463775600 ∧ (5258110265624 : Int) - 5255646490024 = 2463775600 := by decide +kernel
#print axioms change_both
-- D30 pre, D32 post, within 0.05 million RMB
theorem mixed_fit : ((5246010000000 : Int) - 5000000 ≤ 5246014437816 ∧ (5246014437816 : Int) ≤ 5246010000000 + 5000000) ∧ ((5255650000000 : Int) - 5000000 ≤ 5255646490024 ∧ (5255646490024 : Int) ≤ 5255650000000 + 5000000) := by decide +kernel
#print axioms mixed_fit
-- D30 / D32 neither FY2021 pair consistent at display precision
theorem no_single_version : ¬ ((((5246010000000 : Int) - 5000000 ≤ 5246014437816 ∧ (5246014437816 : Int) ≤ 5246010000000 + 5000000) ∧ ((5255650000000 : Int) - 5000000 ≤ 5258110265624 ∧ (5258110265624 : Int) ≤ 5255650000000 + 5000000)) ∨ (((5246010000000 : Int) - 5000000 ≤ 5243550662216 ∧ (5243550662216 : Int) ≤ 5246010000000 + 5000000) ∧ ((5255650000000 : Int) - 5000000 ≤ 5255646490024 ∧ (5255646490024 : Int) ≤ 5255650000000 + 5000000))) := by decide +kernel
#print axioms no_single_version
-- FY2021 reported minus recurring; cents
theorem consistent_difference : (5246014437816 : Int) - 5258110265624 = (5243550662216 : Int) - 5255646490024 ∧ (5246014437816 : Int) - 5258110265624 = -12095827808 := by decide +kernel
#print axioms consistent_difference
-- D30-D32 outside both versions even after two rounding allowances
theorem derived_gap : (5246010000000 : Int) - 5255650000000 - (5246014437816 - 5258110265624) = 2455827808 ∧ (5246010000000 : Int) - 5255650000000 - 10000000 > (5243550662216 - 5255646490024) := by decide +kernel
#print axioms derived_gap
-- Snapshot L21 nearest-display intervals in USD
theorem growth_21 : (51241500000 : Int) * 123750 ≤ 63425000000 * 100000 ∧ (51242500000 : Int) * 123850 ≥ 63415000000 * 100000 := by decide +kernel
#print axioms growth_21
-- Snapshot L41 nearest-display intervals in USD
theorem growth_41 : (51241500000 : Int) * 123415 ≤ 63245000000 * 100000 ∧ (51242500000 : Int) * 123425 ≥ 63235000000 * 100000 := by decide +kernel
#print axioms growth_41
-- Snapshot L53 nearest-display intervals in USD
theorem growth_53 : (50081500000 : Int) * 123405 ≤ 61808500000 * 100000 ∧ (50082500000 : Int) * 123415 ≥ 61807500000 * 100000 := by decide +kernel
#print axioms growth_53
-- Snapshot L55 nearest-display intervals in USD
theorem growth_55 : (50771500000 : Int) * 123815 ≤ 62866500000 * 100000 ∧ (50772500000 : Int) * 123825 ≥ 62865500000 * 100000 := by decide +kernel
#print axioms growth_55
-- Snapshot L64 nearest-display intervals in USD
theorem growth_64 : (51241500000 : Int) * 123550 ≤ 63355000000 * 100000 ∧ (51242500000 : Int) * 123650 ≥ 63345000000 * 100000 := by decide +kernel
#print axioms growth_64
-- Snapshot L101 nearest-display intervals in USD
theorem growth_101 : (51241500000 : Int) * 123950 > 63450000000 * 100000 ∧ (51241500000 : Int) * 123950 - 63450000000 * 100000 = 63839250 * 100000 := by decide +kernel
#print axioms growth_101
-- Snapshot L101 alternative integer-percent precision
theorem whole_pct_compatible : (51242000000 : Int) * 1235 < 63400000000 * 1000 ∧ (51242000000 : Int) * 1245 > 63400000000 * 1000 := by decide +kernel
#print axioms whole_pct_compatible
-- Snapshot L103 nearest-display intervals in USD
theorem growth_103 : (59892500000 : Int) * 122500 ≤ 73650000000 * 100000 ∧ (59893500000 : Int) * 123500 ≥ 73550000000 * 100000 := by decide +kernel
#print axioms growth_103
-- Meta 2024Q1 to 2026Q2, USD millions
theorem above_midpoints : (36455 : Int) * 2 > 34500 + 37000 ∧ (39071 : Int) * 2 > 36500 + 39000 ∧ (40589 : Int) * 2 > 38500 + 41000 ∧ (48385 : Int) * 2 > 45000 + 48000 ∧ (42314 : Int) * 2 > 39500 + 41800 ∧ (47516 : Int) * 2 > 42500 + 45500 ∧ (51242 : Int) * 2 > 47500 + 50500 ∧ (59893 : Int) * 2 > 56000 + 59000 ∧ (56311 : Int) * 2 > 53500 + 56500 ∧ (60801 : Int) * 2 > 58000 + 61000 := by decide +kernel
#print axioms above_midpoints
-- Mean of percentage beats vs prior guidance midpoint
theorem mean_premium : (365/100 : Rat) < ((1410 / 71500 : Rat) * 10) + ((2642 / 75500 : Rat) * 10) + ((1678 / 79500 : Rat) * 10) + ((3770 / 93000 : Rat) * 10) + ((3328 / 81300 : Rat) * 10) + ((7032 / 88000 : Rat) * 10) + ((4484 / 98000 : Rat) * 10) + ((4786 / 115000 : Rat) * 10) + ((2622 / 110000 : Rat) * 10) + ((2602 / 119000 : Rat) * 10) ∧ ((1410 / 71500 : Rat) * 10) + ((2642 / 75500 : Rat) * 10) + ((1678 / 79500 : Rat) * 10) + ((3770 / 93000 : Rat) * 10) + ((3328 / 81300 : Rat) * 10) + ((7032 / 88000 : Rat) * 10) + ((4484 / 98000 : Rat) * 10) + ((4786 / 115000 : Rat) * 10) + ((2622 / 110000 : Rat) * 10) + ((2602 / 119000 : Rat) * 10) < (375/100 : Rat) := by decide +kernel
#print axioms mean_premium
-- P01 adjusted basis vs GAAP 2025 Q3
theorem income_basis : (15440 : Int) > 2709 ∧ (18640 : Int) * 825 < 15440 * 1000 ∧ (15440 : Int) * 1000 < 18640 * 835 := by decide +kernel
#print axioms income_basis
-- Samsonite 2024 HKEX p87 / public filing overview
theorem brand_1 : (103 : Int) * 35886 < 18666 * 200 ∧ (18666 : Int) * 200 < 105 * 35886 := by decide +kernel
#print axioms brand_1
-- Samsonite 2024 HKEX p87 / public filing overview
theorem brand_2 : (47 : Int) * 35886 < 8602 * 200 ∧ (8602 : Int) * 200 < 49 * 35886 := by decide +kernel
#print axioms brand_2
-- Samsonite 2024 HKEX p87 / public filing overview
theorem brand_3 : (33 : Int) * 35886 < 5973 * 200 ∧ (5973 : Int) * 200 < 35 * 35886 := by decide +kernel
#print axioms brand_3
-- Three brand sales at published precision
theorem core_brands : (18666 : Int) + 8602 + 5973 = 33241 ∧ (185 : Int) * 35886 < 33241 * 200 ∧ (33241 : Int) * 200 < 187 * 35886 := by decide +kernel
#print axioms core_brands
end Findings
