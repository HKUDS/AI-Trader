module
import ReportModels.EndWeightCase
open ResearchCore.WeightedGrowth ResearchCore.Finance ReportModels.EndWeightCase
def historical : WeightAt frame 1 .sourceReportedHistorical := ⟨w,"constructed"⟩
#check fromEnd historical ntmRates
