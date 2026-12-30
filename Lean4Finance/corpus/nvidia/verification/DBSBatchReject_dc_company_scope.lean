module
import ResearchCore.Scenarios
open ResearchCore.Scenarios ResearchCore.Finance
def dc : Revenue .dataCenter .forecast := ⟨100,"source"⟩
def oldGuide : Revenue .company .guidance := ⟨45,"source"⟩
def newGuide : Revenue .company .guidance := ⟨54,"source"⟩
def actual : Revenue .company .sourceReportedHistorical := ⟨46.743,"source"⟩
def bad : Revenue .company .assumption := shockLoss (1/5) dc
