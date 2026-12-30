module
public import ResearchCore.CashFlow
@[expose] public section
set_option autoImplicit false
namespace ReportModels.EngineCases
open ResearchCore.CashFlow
-- Protocol SHA256: 55cba2c19375dc53277c770c33032a7cc4f52a870da100050ccc4589777fd4a7
theorem empty : checkedNpv (2 / 25 : ℚ) [] = some (0 / 1 : ℚ) := by
  norm_num [checkedNpv, npv, terminalValue]
theorem immediate : checkedNpv (2 / 25 : ℚ) [(100 / 1 : ℚ)] = some (100 / 1 : ℚ) := by
  norm_num [checkedNpv, npv, terminalValue]
theorem zero_rate : checkedNpv (0 / 1 : ℚ) [(-100 / 1 : ℚ), (30 / 1 : ℚ), (40 / 1 : ℚ), (50 / 1 : ℚ)] = some (20 / 1 : ℚ) := by
  norm_num [checkedNpv, npv, terminalValue]
theorem textbook_mixed : checkedNpv (2 / 25 : ℚ) [(-40000 / 1 : ℚ), (5000 / 1 : ℚ), (8000 / 1 : ℚ), (12000 / 1 : ℚ), (30000 / 1 : ℚ)] = some (542995000 / 177147 : ℚ) := by
  norm_num [checkedNpv, npv, terminalValue]
theorem future_only : checkedNpv (17 / 250 : ℚ) [(0 / 1 : ℚ), (100 / 1 : ℚ), (200 / 1 : ℚ), (300 / 1 : ℚ)] = some (3269075000 / 6344721 : ℚ) := by
  norm_num [checkedNpv, npv, terminalValue]
theorem negative_admissible_rate : checkedNpv (-1 / 5 : ℚ) [(-100 / 1 : ℚ), (30 / 1 : ℚ), (40 / 1 : ℚ), (50 / 1 : ℚ)] = some (3125 / 32 : ℚ) := by
  norm_num [checkedNpv, npv, terminalValue]
theorem negative_flows : checkedNpv (3 / 40 : ℚ) [(-10 / 1 : ℚ), (-12 / 1 : ℚ), (-14 / 1 : ℚ)] = some (-61530 / 1849 : ℚ) := by
  norm_num [checkedNpv, npv, terminalValue]
theorem mixed_fractional : checkedNpv (79 / 1000 : ℚ) [(0 / 1 : ℚ), (1 / 8 : ℚ), (-5 / 4 : ℚ), (7 / 2 : ℚ), (11 / 4 : ℚ)] = some (5228225754875 / 1355457106081 : ℚ) := by
  norm_num [checkedNpv, npv, terminalValue]
theorem invalid_rate_minus_one : checkedNpv (-1 / 1 : ℚ) [(-100 / 1 : ℚ), (100 / 1 : ℚ)] = none := by
  norm_num [checkedNpv, npv, terminalValue]
theorem invalid_rate_below_minus_one : checkedNpv (-11 / 10 : ℚ) [(1 / 1 : ℚ), (2 / 1 : ℚ)] = none := by
  norm_num [checkedNpv, npv, terminalValue]
theorem terminal_psr23_rates : terminalValue (1 / 1 : ℚ) (9 / 200 : ℚ) (17 / 250 : ℚ) = some (1045 / 23 : ℚ) := by
  norm_num [checkedNpv, npv, terminalValue]
theorem terminal_psr26_rates : terminalValue (1 / 1 : ℚ) (21 / 500 : ℚ) (3 / 40 : ℚ) = some (1042 / 33 : ℚ) := by
  norm_num [checkedNpv, npv, terminalValue]
theorem terminal_zero_growth : terminalValue (1 / 1 : ℚ) (0 / 1 : ℚ) (1 / 10 : ℚ) = some (10 / 1 : ℚ) := by
  norm_num [checkedNpv, npv, terminalValue]
theorem terminal_equal_rates : terminalValue (1 / 1 : ℚ) (3 / 40 : ℚ) (3 / 40 : ℚ) = none := by
  norm_num [checkedNpv, npv, terminalValue]
theorem terminal_growth_above_discount : terminalValue (1 / 1 : ℚ) (2 / 25 : ℚ) (3 / 40 : ℚ) = none := by
  norm_num [checkedNpv, npv, terminalValue]
end ReportModels.EngineCases
