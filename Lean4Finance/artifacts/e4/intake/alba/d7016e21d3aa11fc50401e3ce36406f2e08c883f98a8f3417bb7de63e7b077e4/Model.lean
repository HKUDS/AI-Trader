import Std
set_option autoImplicit false
set_option maxHeartbeats 1500000
local notation "ℚ" => Rat
namespace Frozen
def dcfPrice : ℚ := (5367 / 50 : ℚ)
def pePrice : ℚ := (217 / 1 : ℚ)
def wValuation : ℚ := (178 / 1 : ℚ)
def dcf_weight_distance_gap (target : ℚ) (dcf : ℚ) (pe : ℚ) : ℚ := ((target - dcf) - (pe - target))
theorem preflight0 : (((pePrice - dcfPrice) > (0 : ℚ))) := by decide +kernel
#print axioms preflight0
#check (((pePrice - dcfPrice) > (0 : ℚ)) → ((dcf_weight_distance_gap wValuation dcfPrice pePrice) < (0 : ℚ)) : Prop)
end Frozen
