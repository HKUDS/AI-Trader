import Std

/- Sources: p.1 (price 223.47, FVE 280, "from $260", Q1 81.6, guide 91, Q1 DC 75.2);
   p.3 (1-Star 490.00, 5-Star 140.00); p.6 (DC 3->194->361; 50/20/15/8%; >806 FY31; 30x/20x);
   p.7 (80% FY27 total revenue growth); p.12 (Revenue 215,938/357,720/534,779/639,977/736,149/824,603;
   AdjEPS 8.00/12.02); p.13 (Firm 6,198,771; Cash 62,556; Debt 8,468; Equity 6,252,859; shares 24;
   FVE 280; prior 240). Units: USD Mil unless noted; prices/EPS in cents. -/

-- A. p.6 DC chain vs p.12 total revenue
theorem dc_chain_bounds (d27 d28 d29 d30 d31 : Int)
    (h27 : d27 = 361000)
    (h28 : 2 * d28 = 3 * d27)
    (h29 : 5 * d29 = 6 * d28)
    (h30 : 20 * d30 = 23 * d29)
    (h31 : 25 * d31 ≥ 27 * d30) :
    d28 = 541500 ∧ d29 = 649800 ∧ d30 = 747270 ∧ 806000 ≤ d31 ∧ 807052 ≤ d31 := by omega

theorem nonDC_gaps (d27 d28 d29 d30 : Int)
    (h27 : d27 = 361000) (h28 : 2 * d28 = 3 * d27)
    (h29 : 5 * d29 = 6 * d28) (h30 : 20 * d30 = 23 * d29) :
    357720 - d27 = -3280 ∧ 534779 - d28 = -6721
      ∧ 639977 - d29 = -9823 ∧ 736149 - d30 = -11121 := by omega

theorem table_incompatible (d27 d28 d29 d30 n27 n28 n29 n30 : Int)
    (h27 : d27 = 361000) (h28 : 2 * d28 = 3 * d27)
    (h29 : 5 * d29 = 6 * d28) (h30 : 20 * d30 = 23 * d29)
    (e27 : 357720 = d27 + n27) (e28 : 534779 = d28 + n28)
    (e29 : 639977 = d29 + n29) (e30 : 736149 = d30 + n30)
    (p27 : 0 ≤ n27) (p28 : 0 ≤ n28) (p29 : 0 ≤ n29) (p30 : 0 ≤ n30) : False := by omega

theorem fy31_nonDC_shrinks (d30 d31 n31 n26 : Int)
    (h30 : 20 * d30 = 23 * 649800) (h31 : 25 * d31 ≥ 27 * d30)
    (e31 : 824603 = d31 + n31) (p31 : 0 ≤ n31) (h26 : n26 = 215938 - 194000) :
    n31 < n26 ∧ 975 * 824603 < 1000 * d31 := by omega

-- B. p.7 growth text vs p.12 table, and H2 shape from p.1
theorem fy27_growth_band (r26 r27 : Int) (h26 : r26 = 215938) (h27 : r27 = 357720) :
    1656 * r26 < 1000 * r27 ∧ 1000 * r27 < 1658 * r26 ∧ 5 * r27 ≠ 9 * r26 := by omega

theorem h2_shape (q1 q2 r27 r80 : Int)
    (hq1 : q1 = 81600) (hq2 : q2 = 91000) (hr : r27 = 357720)
    (h80 : 5 * r80 ≥ 9 * 215938) :
    r27 - q1 - q2 = 185120 ∧ 2 * q2 < r27 - q1 - q2 ∧ r27 - q1 - q2 < 2 * 93000
      ∧ 2 * 108000 < r80 - q1 - q2 := by omega

-- C. p.6 stated multiples vs p.12 adjusted EPS and p.13 prior FVE
theorem mult_stale (fve e27 e28 : Int)
    (hf : fve = 28000) (h27 : e27 = 800) (_h28 : e28 = 1202)
    (hc27 : fve ≤ 30 * e27) (_hc28 : fve ≤ 20 * e28) : False := by omega

theorem mult_actual (fve e27 e28 : Int)
    (hf : fve = 28000) (h27 : e27 = 800) (h28 : e28 = 1202) :
    fve = 35 * e27 ∧ 23 * e28 < fve ∧ fve < 24 * e28 := by omega

theorem mult_at_prior_240 (fve e27 e28 : Int)
    (hf : fve = 24000) (h27 : e27 = 800) (h28 : e28 = 1202) :
    fve = 30 * e27 ∧ fve < 20 * e28 ∧ 20 * e28 - fve ≤ 40 := by omega

-- D. p.13 DCF summary
theorem dcf_equity_bridge : 6198771 + 62556 - 8468 = 6252859 := by omega

theorem dcf_gap : 280 * 24000 - 6252859 = 467141 := by omega

theorem dcf_per_share_mismatch : ¬ (280 * 24000 = 6252859) := by decide

theorem dcf_implied_260 : 260 * 24000 ≤ 6252859 ∧ 6252859 < 261 * 24000 := by decide

theorem shares_for_280 : 22332 * 280 ≥ 6252859 ∧ 22331 * 280 < 6252859 := by decide

theorem mcap_shares (mc px : Int) (hm : mc = 5412560) (hp : px = 22347) :
    24000 * px ≤ 100 * mc ∧ 100 * mc < 25000 * px := by omega

theorem mcap_contradicts_280_shares (mc px : Int) (hm : mc = 5412560) (hp : px = 22347) :
    100 * mc > 22332 * px := by omega

-- E. Passes: rating arithmetic (p.1, p.3, p.18)
theorem price_fve_ratio (p f : Int) (hp : p = 22347) (hf : f = 28000) :
    79 * f ≤ 100 * p ∧ 100 * p < 80 * f := by omega

theorem star_band_prices (f : Int) (hf : f = 28000) :
    2 * 14000 = f ∧ 4 * 49000 = 7 * f := by omega

-- F. p.1 Q1 non-DC run-rate
theorem q1_nonDC (tot dc nd : Int) (ht : tot = 81600) (hd : dc = 75200)
    (heq : tot = dc + nd) :
    nd = 6400 ∧ 4 * nd = 25600 ∧ 25600 > 215938 - 194000 := by omega
