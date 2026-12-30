module
import ReportModels.StrategyCases
public meta import ResearchCore.Strategy
public meta import ResearchCore.Finance
open ResearchCore.Strategy ResearchCore.Finance
def emit (name : String) (value : Option ℚ) : IO Unit :=
  match value with
  | none => IO.println s!"NONE|{name}"
  | some q => IO.println s!"NUM|{name}|{q.num}|{q.den}"
#eval emit "psr-1c896873b1ab:numeric:0" (referenceReturn .long (5311 / 50 : ℚ) (9507 / 100 : ℚ))
#eval emit "psr-1c896873b1ab:numeric:1" (referenceReturn .long (5311 / 50 : ℚ) (120 / 1 : ℚ))
#eval emit "psr-1c896873b1ab:numeric:2" (rewardRisk .long (5311 / 50 : ℚ) (9507 / 100 : ℚ) (120 / 1 : ℚ))
#eval emit "psr-1c896873b1ab:numeric:3" (some ((15500 / 1 : ℚ)/(383 / 1 : ℚ)))
#eval emit "psr-483a679045a0:numeric:0" (evaluateRatio .growth (83 / 50 : ℚ) (41 / 20 : ℚ))
#eval emit "psr-483a679045a0:numeric:1" (evaluateRatio .growth (2910 / 1 : ℚ) (3210 / 1 : ℚ))
#eval emit "psr-483a679045a0:numeric:2" (evaluateRatio .share (3210 / 1 : ℚ) (289 / 1 : ℚ))
#eval emit "psr-483a679045a0:numeric:3" (evaluateRatio .growth (289 / 1 : ℚ) (100 / 1 : ℚ))
#eval emit "psr-483a679045a0:numeric:4" (some (100*((100 / 1 : ℚ)-(289 / 1 : ℚ))/(3210 / 1 : ℚ)))
