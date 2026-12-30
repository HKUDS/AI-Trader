module
import ReportModels.EndWeightCase
open ResearchCore.WeightedGrowth ResearchCore.Finance ReportModels.EndWeightCase
def otherFrame : Scope := {frame with entity := "AMD"}
def otherWeight : WeightAt otherFrame 1 .forecast := ⟨w,"constructed"⟩
#check fromEnd otherWeight ntmRates
