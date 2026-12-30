module
import FinLean

-- Deliberately false: the actual result is 5%, not 15%.
-- This file must fail compilation; it is not part of the library build.
example : FinLean.revenueGrowth (1 / 5) (4 / 5) (7 / 10) = 3 / 20 := by
  rw [FinLean.corrected_forecast_growth]
  norm_num
