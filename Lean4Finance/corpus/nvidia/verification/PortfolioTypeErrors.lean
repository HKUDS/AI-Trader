import ReportModels.OtherReports
open ResearchCore.ReportRoutes ReportModels.OtherReports
example (x : Input .inventoryFY26 .salesChange .displayed) := impliedMargin x approximateCut
example (x : Input .blackwellFY26 .salesChange .displayed) (p : Input .inventoryFY26 .profitChange .displayed) := impliedMargin x p
example (x : Input .guidanceFY24 .salesChange .displayed) (p : Input .rollFY27 .profitChange .displayed) := impliedMargin x p
example (x : Input .rollFY27 .book .scenario) := bookPrice x ⟨20,"wrong issuer"⟩
example (x : Input .mayFYApr27 .price .scenario) := bookPrice x ⟨20,"price as book"⟩
example (x : Input .mayFYApr27 .book .scenario) (m : Input .mayFYApr27 .wacc .displayed) := bookPrice x m
