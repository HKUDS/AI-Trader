module
import ReportModels.EngineCases
import ReportModels.PSR23
public meta import ResearchCore.Finance
public meta import ResearchCore.CashFlow
public meta import ReportModels.PSR23
open ResearchCore.CashFlow ReportModels.PSR23
def emit (name : String) (value : Option ℚ) : IO Unit :=
  match value with
  | none => IO.println s!"NONE|{name}"
  | some q => IO.println s!"NUM|{name}|{q.num}|{q.den}"
#eval emit "empty" (checkedNpv (2 / 25 : ℚ) [])
#eval emit "immediate" (checkedNpv (2 / 25 : ℚ) [(100 / 1 : ℚ)])
#eval emit "zero_rate" (checkedNpv (0 / 1 : ℚ) [(-100 / 1 : ℚ), (30 / 1 : ℚ), (40 / 1 : ℚ), (50 / 1 : ℚ)])
#eval emit "textbook_mixed" (checkedNpv (2 / 25 : ℚ) [(-40000 / 1 : ℚ), (5000 / 1 : ℚ), (8000 / 1 : ℚ), (12000 / 1 : ℚ), (30000 / 1 : ℚ)])
#eval emit "future_only" (checkedNpv (17 / 250 : ℚ) [(0 / 1 : ℚ), (100 / 1 : ℚ), (200 / 1 : ℚ), (300 / 1 : ℚ)])
#eval emit "negative_admissible_rate" (checkedNpv (-1 / 5 : ℚ) [(-100 / 1 : ℚ), (30 / 1 : ℚ), (40 / 1 : ℚ), (50 / 1 : ℚ)])
#eval emit "negative_flows" (checkedNpv (3 / 40 : ℚ) [(-10 / 1 : ℚ), (-12 / 1 : ℚ), (-14 / 1 : ℚ)])
#eval emit "mixed_fractional" (checkedNpv (79 / 1000 : ℚ) [(0 / 1 : ℚ), (1 / 8 : ℚ), (-5 / 4 : ℚ), (7 / 2 : ℚ), (11 / 4 : ℚ)])
#eval emit "invalid_rate_minus_one" (checkedNpv (-1 / 1 : ℚ) [(-100 / 1 : ℚ), (100 / 1 : ℚ)])
#eval emit "invalid_rate_below_minus_one" (checkedNpv (-11 / 10 : ℚ) [(1 / 1 : ℚ), (2 / 1 : ℚ)])
#eval emit "terminal_psr23_rates" (terminalValue (1 / 1 : ℚ) (9 / 200 : ℚ) (17 / 250 : ℚ))
#eval emit "terminal_psr26_rates" (terminalValue (1 / 1 : ℚ) (21 / 500 : ℚ) (3 / 40 : ℚ))
#eval emit "terminal_zero_growth" (terminalValue (1 / 1 : ℚ) (0 / 1 : ℚ) (1 / 10 : ℚ))
#eval emit "terminal_equal_rates" (terminalValue (1 / 1 : ℚ) (3 / 40 : ℚ) (3 / 40 : ℚ))
#eval emit "terminal_growth_above_discount" (terminalValue (1 / 1 : ℚ) (2 / 25 : ℚ) (3 / 40 : ℚ))
#eval emit "PSR23:step:growth2021" (some growth2021)
#eval emit "PSR23:step:growth2022" (some growth2022)
#eval emit "PSR23:step:growth2023" (some growth2023)
#eval emit "PSR23:step:mean_growth" (some meanGrowth)
#eval emit "PSR23:step:rubric_score" (some score)
