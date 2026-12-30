import ResearchExtensions.ForwardMultiple
import ResearchCore.Finance

namespace ZacksJanuary
open ResearchExtensions.ForwardMultiple

-- 只比较表列中心值。报告第 1 页脚注区分报价日、正文和预测时点。
-- @source 1,2,147,148,420,423
def incompatibleAtCenters : Prop :=
  ∀ e : ℚ, ¬ CommonForwardEps (14943/100) 157 (3658/100) (3841/100) e

theorem checkCenters : incompatibleAtCenters := by
  intro e
  apply no_common_eps_of_cross_ne
  norm_num

-- @source 1,2,420,423
-- 若按整美元披露，按第 7 页两倍数倒推的金额可以显示为原文 157 美元。
def printedDollarCompatible : Prop :=
  ResearchCore.Finance.Within ((14943/100) * (3841/100) / (3658/100)) 157 (1/2)

theorem checkDollar : printedDollarCompatible := by
  unfold printedDollarCompatible ResearchCore.Finance.Within
  norm_num

end ZacksJanuary
