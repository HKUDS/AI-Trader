module
import ReportModels.EndWeightCase
public meta import ReportModels.EndWeightCase
public meta import ResearchCore.WeightedGrowth
open ReportModels.EndWeightCase ResearchCore.WeightedGrowth
def emit (key : String) (v : Option ℚ) : IO Unit := match v with | none => IO.println s!"NONE|{key}" | some x => IO.println s!"NUM|{key}|{x.num}|{x.den}"
#eval emit "base_left" (some (baseLeft w a))
#eval emit "base_right" (some (baseRight w b))
#eval emit "base_total" (some (baseTotal w a b))
#eval emit "aggregate_ntm" (aggregateNTM)
#eval emit "aggregate_stm" (aggregateSTM)
#eval emit "two_window_growth" (twoWindows)
#eval emit "inferred_base_share" (some (baseLeft w a/baseTotal w a b))
#eval emit "wrong_start_weight_diagnostic" (some wrongStartArithmetic)
