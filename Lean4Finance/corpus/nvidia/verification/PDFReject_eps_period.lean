module
import ResearchCore.EPS
open ResearchCore.EPS ResearchCore.Finance
def f : Frame := ⟨"NVIDIA", "FY3Q24", "GAAP", .usd⟩
def income : Earnings f .sourceReportedHistorical := ⟨100,"income"⟩
def shares : WeightedShares f .basic .sourceReportedHistorical := ⟨10,"shares"⟩
def other : WeightedShares {f with period := "FY4Q24"} .basic .sourceReportedHistorical := ⟨10,"x"⟩
#check compute income other
