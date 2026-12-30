import ResearchCore.Finance
open ResearchCore.Finance
namespace ZacksTypeReview

-- Separately compiled audit of the printed amounts and margins, no changes to the frozen specification.
-- @source 121,202,203
theorem reported_billions : (6092 : ℚ) / 100 ≠ 60922 / 1000 ∧
    Within ((60922 : ℚ) / 1000) (6092 / 100) (1 / 200) := by
  unfold Within
  norm_num

-- @source 347,351,353
theorem current_margin : (75 : ℚ) - 87/10 = 663/10 := by norm_num
theorem prior_margin : (75 : ℚ) - 112/10 = 638/10 := by norm_num

end ZacksTypeReview
