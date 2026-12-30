import Std

/-! NVDA Zacks report, 2025-05-30. Units: EPS in US cents; revenue/debt in $ millions;
    ratios in basis points (bp). Page numbers = physical PDF pages. -/

-- (1) FY26 aggregates vs their own quarterly path  [p1 table; p9 growth 43.14%/49.30%]
theorem sumQ26eps : 81 + 102 + 113 + 121 = 417 := by decide          -- p1: 0.81A,1.02E,1.13E,1.21E
theorem annualEpsGap : 417 + 11 = 428 := by decide                   -- p1 annual 4.28 exceeds sum by 11c (2.6%)
theorem sumQ26rev : 44062 + 45948 + 50937 + 54890 = 195837 := by decide
theorem annualRevGap : 194806 + 1031 = 195837 := by decide           -- p1 annual BELOW sum by 1031 (0.53%)
-- same share count: 428/194806 > 417/195837  => annual figures embed a HIGHER net margin
theorem annualMarginHigher : 417 * 194806 < 428 * 195837 := by decide -- ~3.2% relative

-- (2) Price target basis  [p8: 32.01x; p1: 30.49x, P/E F1 32.52; p9: Earnings Yield 3.01%]
theorem rollFwd : 102 + 113 + 121 + 123 = 459 := by decide           -- Q2FY26..Q1FY27, p1
theorem tgtAboveF1 : 3201 * 428 < 14600 * 100 := by decide           -- $146 is >32.01x on F1 4.28 (=34.1x)
theorem tgtBelowRoll : 14600 * 100 < 3201 * 459 := by decide         -- and <32.01x on rolling 4.59 (=31.8x)
theorem pxAboveF1 : 3049 * 428 < 13919 * 100 := by decide
theorem pxBelowRoll : 13919 * 100 < 3049 * 459 := by decide
-- the two disclosed multiples imply EPS bases within 1% of each other, yet both are undisclosed
theorem multBasesAgree : 100 * (13919 * 100 * 3201) < 101 * (14600 * 100 * 3049) := by decide
-- earnings yield 3.01% (p9) is not 1/32.52 (3.08%): it matches the quarterly-sum base
theorem yieldMismatch : 301 * 3252 < 100 * 100 * 100 := by decide     -- 3.01% < 1/32.52

-- (3) Leverage  [p3: debt/total capital 0.16 vs industry 0.30; p9: 9.17%, D/E 0.10; p3: LTD 8.46B]
theorem p9band_lo : 916 * (8460 + 83790) < 8460 * 10000 := by decide -- ~9.17% with E=83.79B
theorem p9band_hi : 8460 * 10000 < 918 * (8460 + 83790) := by decide
theorem not16pct : 8460 * 100 < 16 * (8460 + 80571) := by decide     -- D/E 0.10 (rounded) => <16%
theorem p3impliesDE : 10 * 84 < 16 * 100 := by decide                -- 16% debt/capital => D/E 0.19 > 0.10

-- (4) H20 vs guidance  [p4: -$2.5B Q1, -$8B Q2; p6: guide $45B +/-2%; p1: Q2E 45,948]
theorem consensusAboveBand : 45000 * 102 / 100 = 45900 := by decide
theorem consensusTop : 45900 < 45948 := by decide                    -- consensus at/above +2% edge
theorem guideGap : 45948 - 45000 = 948 := by decide
theorem h20dominates : 948 < 8000 := by decide                       -- loss is 8.4x the guide-consensus gap
theorem exH20accel : 44062 * 44062 < 53000 * 39331 := by decide      -- (45+8)/44.062 > 44.062/39.331

-- (5) Gross margin  [p5: 61%, -12.5pp QoQ, $4.5B charge; p6: Q2 guide 72% +/-50bp]
theorem q4gm : 6100 + 1250 = 7350 := by decide                      -- implied Q4FY25 73.5%
theorem chargeShare : 100 * (4500 * 10000) < 82 * (1250 * 44062) := by decide  -- charge ~82% of decline
theorem guideBeatsExCharge : 6100 * 44062 + 4500 * 10000 < 7200 * 44062 := by decide -- 71.2% < 72%
theorem guideBelowQ4 : 7200 * 44062 < 7350 * 44062 := by decide      -- but 1.5pp below Q4FY25
