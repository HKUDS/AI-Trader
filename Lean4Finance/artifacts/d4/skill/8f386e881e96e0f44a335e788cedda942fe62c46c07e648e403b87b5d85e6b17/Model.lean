import Std
set_option autoImplicit false
set_option maxHeartbeats 1500000
local notation "ℚ" => Rat
namespace Frozen
def wacc_curr : ℚ := (15 / 2 : ℚ)
def wacc_prev : ℚ := (79 / 10 : ℚ)
def waccDropBps (prev : ℚ) (curr : ℚ) : ℚ := ((prev - curr) * (100 : ℚ))
def waccDropRatio (prev : ℚ) (curr : ℚ) : ℚ := ((prev - curr) / prev)
theorem preflight0 : ((wacc_prev > (0 : ℚ)) ∧ (wacc_curr > (0 : ℚ))) := by decide +kernel
#print axioms preflight0
#check ((wacc_prev > (0 : ℚ)) → (wacc_curr > (0 : ℚ)) → (wacc_curr < wacc_prev) : Prop)
#check ((wacc_prev > (0 : ℚ)) → (wacc_curr > (0 : ℚ)) → ((waccDropBps wacc_prev wacc_curr) > (0 : ℚ)) : Prop)
#check ((wacc_prev > (0 : ℚ)) → (wacc_curr > (0 : ℚ)) → ((waccDropBps wacc_prev wacc_curr) > (1 : ℚ)) : Prop)
#check ((wacc_prev > (0 : ℚ)) → (wacc_curr > (0 : ℚ)) → ((waccDropBps wacc_prev wacc_curr) < (100 : ℚ)) : Prop)
#check ((wacc_prev > (0 : ℚ)) → (wacc_curr > (0 : ℚ)) → ((waccDropRatio wacc_prev wacc_curr) > (0 : ℚ)) : Prop)
end Frozen
