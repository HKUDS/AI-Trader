import Std
set_option autoImplicit false
set_option maxHeartbeats 1500000
local notation "ℚ" => Rat
namespace Frozen
def patmiPct : ℚ := (18 / 1 : ℚ)
def revenuePct : ℚ := (21 / 1 : ℚ)
def attainmentGap (revenuePct : ℚ) (patmiPct : ℚ) : ℚ := (revenuePct - patmiPct)
theorem preflight0 : ((revenuePct > patmiPct)) := by decide +kernel
#print axioms preflight0
#check (((attainmentGap revenuePct patmiPct) > (0 : ℚ)) : Prop)
#check (∀ (patmiWitness : ℚ) (revenueWitness : ℚ), (revenueWitness > patmiWitness) → ((attainmentGap revenueWitness patmiWitness) > (0 : ℚ)) : Prop)
end Frozen
