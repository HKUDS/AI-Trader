module
public import ResearchCore.CashFlow
@[expose] public section
set_option autoImplicit false
namespace ReportModels.PSR23
open ResearchCore.Finance ResearchCore.CashFlow
-- Reading SHA256: 271b6a61a9c9178adac5be59a1be9c3d92b0a7d29ce0c87b1cf299976ebd6f0c
-- Same-agent chart reading; nominal labels and declared arithmetic-mean interpretation.
def revenue2020_context : Context := ⟨"NVIDIA", "revenue", "as-reported chart label", "FY2020", .usd, .billion⟩
def revenue2020 : Quantity revenue2020_context .sourceReportedHistorical := ⟨(109 / 10 : ℚ), "PSR23:figure2:revenue:FY2020"⟩
def revenue2021_context : Context := ⟨"NVIDIA", "revenue", "as-reported chart label", "FY2021", .usd, .billion⟩
def revenue2021 : Quantity revenue2021_context .sourceReportedHistorical := ⟨(167 / 10 : ℚ), "PSR23:figure2:revenue:FY2021"⟩
def revenue2022_context : Context := ⟨"NVIDIA", "revenue", "as-reported chart label", "FY2022", .usd, .billion⟩
def revenue2022 : Quantity revenue2022_context .sourceReportedHistorical := ⟨(269 / 10 : ℚ), "PSR23:figure2:revenue:FY2022"⟩
def revenue2023_context : Context := ⟨"NVIDIA", "revenue", "as-reported chart label", "FY2023", .usd, .billion⟩
def revenue2023 : Quantity revenue2023_context .sourceReportedHistorical := ⟨(27 / 1 : ℚ), "PSR23:figure2:revenue:FY2023"⟩
def growth2021 : ℚ := growthPercent revenue2020.value revenue2021.value
theorem growth2021_typed_execution : evaluateGrowthTyped revenue2020 revenue2021 (by decide) = some growth2021 := by
  norm_num [evaluateGrowthTyped, evaluateRatio, growthPercent, revenue2020, revenue2020_context, revenue2021, revenue2021_context, revenue2022, revenue2022_context, revenue2023, revenue2023_context, growth2021]
theorem growth2021_value : growth2021 = (5800 / 109 : ℚ) := by
  norm_num [growthPercent, revenue2020, revenue2020_context, revenue2021, revenue2021_context, revenue2022, revenue2022_context, revenue2023, revenue2023_context, growth2021]
def growth2022 : ℚ := growthPercent revenue2021.value revenue2022.value
theorem growth2022_typed_execution : evaluateGrowthTyped revenue2021 revenue2022 (by decide) = some growth2022 := by
  norm_num [evaluateGrowthTyped, evaluateRatio, growthPercent, revenue2020, revenue2020_context, revenue2021, revenue2021_context, revenue2022, revenue2022_context, revenue2023, revenue2023_context, growth2021, growth2022]
theorem growth2022_value : growth2022 = (10200 / 167 : ℚ) := by
  norm_num [growthPercent, revenue2020, revenue2020_context, revenue2021, revenue2021_context, revenue2022, revenue2022_context, revenue2023, revenue2023_context, growth2021, growth2022]
def growth2023 : ℚ := growthPercent revenue2022.value revenue2023.value
theorem growth2023_typed_execution : evaluateGrowthTyped revenue2022 revenue2023 (by decide) = some growth2023 := by
  norm_num [evaluateGrowthTyped, evaluateRatio, growthPercent, revenue2020, revenue2020_context, revenue2021, revenue2021_context, revenue2022, revenue2022_context, revenue2023, revenue2023_context, growth2021, growth2022, growth2023]
theorem growth2023_value : growth2023 = (100 / 269 : ℚ) := by
  norm_num [growthPercent, revenue2020, revenue2020_context, revenue2021, revenue2021_context, revenue2022, revenue2022_context, revenue2023, revenue2023_context, growth2021, growth2022, growth2023]
def annualGrowth : List ℚ := [growth2021, growth2022, growth2023]
def meanGrowth : ℚ := (meanPercent annualGrowth).getD 0
def reportedEbitdaMargin : ℚ := (21 / 1 : ℚ)
def score : ℚ := rubricScore meanGrowth reportedEbitdaMargin
theorem mean_valid : meanPercent annualGrowth = some meanGrowth := by
  norm_num [Within, abs_of_nonneg, abs_of_nonpos, revenue2020, revenue2020_context, revenue2021, revenue2021_context, revenue2022, revenue2022_context, revenue2023, revenue2023_context, growth2021, growth2022, growth2023, annualGrowth, meanGrowth, reportedEbitdaMargin, score, meanPercent, rubricScore, growthPercent]
theorem mean_value : meanGrowth = (187149300 / 4896607 : ℚ) := by
  norm_num [Within, abs_of_nonneg, abs_of_nonpos, revenue2020, revenue2020_context, revenue2021, revenue2021_context, revenue2022, revenue2022_context, revenue2023, revenue2023_context, growth2021, growth2022, growth2023, annualGrowth, meanGrowth, reportedEbitdaMargin, score, meanPercent, rubricScore, growthPercent]
theorem mean_rounding : Within meanGrowth (38 / 1 : ℚ) (1 / 2) := by
  norm_num [Within, abs_of_nonneg, abs_of_nonpos, revenue2020, revenue2020_context, revenue2021, revenue2021_context, revenue2022, revenue2022_context, revenue2023, revenue2023_context, growth2021, growth2022, growth2023, annualGrowth, meanGrowth, reportedEbitdaMargin, score, meanPercent, rubricScore, growthPercent]
theorem score_value : score = (289978047 / 4896607 : ℚ) := by
  norm_num [Within, abs_of_nonneg, abs_of_nonpos, revenue2020, revenue2020_context, revenue2021, revenue2021_context, revenue2022, revenue2022_context, revenue2023, revenue2023_context, growth2021, growth2022, growth2023, annualGrowth, meanGrowth, reportedEbitdaMargin, score, meanPercent, rubricScore, growthPercent]
theorem score_rounding : Within score (59 / 1 : ℚ) (1 / 2) := by
  norm_num [Within, abs_of_nonneg, abs_of_nonpos, revenue2020, revenue2020_context, revenue2021, revenue2021_context, revenue2022, revenue2022_context, revenue2023, revenue2023_context, growth2021, growth2022, growth2023, annualGrowth, meanGrowth, reportedEbitdaMargin, score, meanPercent, rubricScore, growthPercent]
theorem threshold : (40 / 1 : ℚ) < score := by
  norm_num [Within, abs_of_nonneg, abs_of_nonpos, revenue2020, revenue2020_context, revenue2021, revenue2021_context, revenue2022, revenue2022_context, revenue2023, revenue2023_context, growth2021, growth2022, growth2023, annualGrowth, meanGrowth, reportedEbitdaMargin, score, meanPercent, rubricScore, growthPercent]
end ReportModels.PSR23
