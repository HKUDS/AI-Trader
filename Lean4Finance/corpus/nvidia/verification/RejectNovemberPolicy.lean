import ResearchCore.MetricPolicy
open ResearchCore.MetricPolicy
example (x : Metric ⟨.nvda, .fyJan 2027, .gaap, .scenario, 20261120⟩ .eps .usdPerShare) : ℚ := (price13 x).value
example (x : Metric ⟨.nvda, .forward, .gaap, .scenario, 20261120⟩ .eps .usdPerShare) : ℚ := (price13 x).value
example (x : Metric ⟨.nvda, .cy 2027, .gaap, .historical, 20261120⟩ .eps .usdPerShare) : ℚ := (price13 x).value
example (x : Metric ⟨.cloudIndustry, .cy 2027, .gaap, .scenario, 20261120⟩ .eps .usdPerShare) : ℚ := (price13 x).value
example (x : Metric ⟨.nvda, .cy 2027, .gaap, .scenario, 20261120⟩ .eps .usdMillion) : ℚ := (price13 x).value
example (x : Metric ⟨.nvda, .cy 2027, .gaap, .scenario, 20261120⟩ .profit .usdPerShare) : ℚ := (price13 x).value
example (x : Metric ⟨.nvda, .cy 2027, .gaap, .scenario, 20261120⟩ .eps .usdPerShare) (y : Metric ⟨.nvda, .cy 2027, .nonGaapOut, .scenario, 20261120⟩ .eps .usdPerShare) : ℚ := compareLike x y
example (x : Metric ⟨.nvda, .cy 2027, .nonGaapIn, .scenario, 20261120⟩ .eps .usdPerShare) (y : Metric ⟨.nvda, .cy 2027, .nonGaapOut, .scenario, 20261120⟩ .eps .usdPerShare) : ℚ := compareLike x y
example (x : Metric ⟨.nvda, .cy 2027, .gaap, .scenario, 20261120⟩ .eps .usdPerShare) (y : Metric ⟨.nvda, .cy 2027, .gaap, .scenario, 20261118⟩ .eps .usdPerShare) : ℚ := compareLike x y
example (x y : Metric ⟨.nvda, .cy 2027, .gaap, .scenario, 20261120⟩ .rate .pct) : Metric ⟨.nvda, .cy 2027, .gaap, .scenario, 20261120⟩ .rate .pct := rateGap x y
