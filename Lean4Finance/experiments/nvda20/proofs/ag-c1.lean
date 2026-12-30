import Std

namespace NVDA

-- 单位：EPS 与价格均以美分计；倍数取整数倍；增速取整数百分点。
def eps17 : Int := 257     -- p.2 "up from $2.57 for FY17"
def eps18 : Int := 280     -- p.2 "Street now at $2.80 for FY18"
def eps19 : Int := 310     -- 由 31x/28x 互推（推导值，非原文披露）
def pe18 : Int := 31       -- p.2 "Trading at 31-times FY18"
def pe19 : Int := 28       -- p.2 "28-times FY19"
def target : Int := 13000  -- p.1 "Target Price: $130"
def g18 : Int := 9         -- p.2 "(9% growth)"
def pegClaim : Int := 19   -- p.2 "PEGs in the 1.9-times range"（十分位）

-- (1) 9% 为四舍五入：真实增速落在 (8%, 9%]
theorem growth_rounds_to_9 :
    108 * eps17 < 100 * eps18 ∧ 100 * eps18 ≤ 109 * eps17 := by
  unfold eps17 eps18; omega

-- (2) 两个倍数自洽：31x FY18 与 28x FY19 对应同一价格 $86.80
theorem implied_price : pe18 * eps18 = 8680 := by decide
theorem fy19_eps_consistent : pe19 * eps19 = pe18 * eps18 := by decide

-- 隐含 FY19 增速落在 (10%, 11%]，与“减速但仍增长”叙事一致
theorem fy19_growth :
    110 * eps18 < 100 * eps19 ∧ 100 * eps19 ≤ 111 * eps18 := by
  unfold eps18 eps19; omega

-- (3) 目标价对应 FY18 倍数落在 (46x, 47x]，远高于文中 31x
theorem target_multiple : 46 * eps18 < target ∧ target ≤ 47 * eps18 := by
  unfold eps18 target; omega

-- 相对隐含现价的上行幅度落在 (49%, 50%]
theorem upside_band :
    49 * (pe18 * eps18) < 100 * (target - pe18 * eps18) ∧
    100 * (target - pe18 * eps18) ≤ 50 * (pe18 * eps18) := by
  decide

-- 目标价倍数超过历史 20x（p.2）的两倍
theorem target_exceeds_2x_history (hist : Int) (hh : hist ≤ 20) :
    2 * hist * eps18 < target := by
  unfold eps18 target; omega

-- (4) PEG 与披露增速不相容：pe≥31 且 g≤9 ⟹ PEG>2.0
theorem no_low_peg (pe g : Int) (hpe : pe ≥ pe18) (hg : g ≤ g18) :
    20 * g < 10 * pe := by
  unfold pe18 g18 at *; omega

-- 若 PEG≤1.9 且 P/E=31，则所需增速 ≥17%（约为披露 9% 的两倍）
theorem peg_needs_17 (g : Int) (h : 10 * pe18 ≤ pegClaim * g) : 17 ≤ g := by
  unfold pe18 pegClaim at h; omega

-- 若 PEG≤1.9 且 P/E=28（FY19 口径），仍需增速 ≥15%
theorem fy19_peg_needs_15 (g : Int) (h : 10 * pe19 ≤ pegClaim * g) : 15 ≤ g := by
  unfold pe19 pegClaim at h; omega

-- (5) 目标价口径下 PEG>5（g≤9 时 5g·EPS < 目标价）
theorem target_peg_above_5 (g : Int) (hg : g ≤ g18) :
    5 * g * eps18 < target := by
  unfold g18 eps18 target at *; omega

-- (6) 数据中心 $409M（p.1）：+186% YoY 隐含上年同期 $143M；+38% QoQ 隐含上季 $296M
def dc : Int := 409
theorem dc_yoy_base : 286 * 143 ≤ 100 * dc ∧ 100 * dc < 287 * 143 := by
  unfold dc; omega
theorem dc_qoq_base : 138 * 296 ≤ 100 * dc ∧ 100 * dc < 139 * 296 := by
  unfold dc; omega

end NVDA
