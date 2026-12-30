module
import ResearchCore.EPS
open ResearchCore.EPS ResearchCore.Finance
def f : Frame := ⟨"NVIDIA", "FY3Q24", "GAAP", .usd⟩
def income : Earnings f .sourceReportedHistorical := ⟨100,"income"⟩
def shares : WeightedShares f .basic .sourceReportedHistorical := ⟨10,"shares"⟩
def v : PerShare f .basic .sourceReportedHistorical := ⟨10,"i","s"⟩
def bad : PerShare f .diluted .sourceReportedHistorical := v
