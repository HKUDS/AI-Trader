module
public import ResearchCore.EvidenceCoverage
public import Mathlib.Tactic.FieldSimp
public import Mathlib.Tactic.Ring
public import Mathlib.Tactic.Linarith

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.AggregateMargins
open ResearchCore.Finance ResearchCore.EvidenceCoverage

/- Percent units stay percent units. The year/scope/role are source labels,
   not independently established accounting or fiscal compatibility. -/
structure QuarterMargins (entity scope year : String) (metric : MarginMetric)
    (role : EpistemicRole) where
  q1 : ℚ
  q2 : ℚ
  q3 : ℚ
  source : String
structure RevenueGrowth (entity scope year : String) (role : EpistemicRole) where
  q2QoQ : ℚ
  q3QoQ : ℚ
  source : String

def factor (growthPercent : ℚ) : ℚ := 1 + growthPercent / 100
def weighted (r1 r2 r3 m1 m2 m3 : ℚ) : ℚ :=
  (r1*m1+r2*m2+r3*m3)/(r1+r2+r3)
def fromFactors (f2 f3 m1 m2 m3 : ℚ) : ℚ :=
  weighted 1 f2 (f2*f3) m1 m2 m3
def aggregate {e s y : String} {m : MarginMetric} {role : EpistemicRole}
    (v : QuarterMargins e s y m role) (g : RevenueGrowth e s y role) : Option ℚ :=
  if 0 < factor g.q2QoQ ∧ 0 < factor g.q3QoQ then
    some (fromFactors (factor g.q2QoQ) (factor g.q3QoQ) v.q1 v.q2 v.q3)
  else none

theorem scale_invariant (k r1 r2 r3 m1 m2 m3 : ℚ) (hk : k ≠ 0) :
    weighted (k*r1) (k*r2) (k*r3) m1 m2 m3 = weighted r1 r2 r3 m1 m2 m3 := by
  unfold weighted
  rw [show k*r1*m1+k*r2*m2+k*r3*m3=k*(r1*m1+r2*m2+r3*m3) by ring]
  rw [show k*r1+k*r2+k*r3=k*(r1+r2+r3) by ring]
  exact mul_div_mul_left _ _ hk

theorem growth_reconstruction (r1 f2 f3 m1 m2 m3 : ℚ) (hr : r1 ≠ 0) :
    weighted r1 (r1*f2) (r1*f2*f3) m1 m2 m3 = fromFactors f2 f3 m1 m2 m3 := by
  rw [show r1=r1*1 by ring, show r1*1*f2*f3=r1*1*(f2*f3) by ring]
  simpa [fromFactors] using scale_invariant (r1*1) 1 f2 (f2*f3) m1 m2 m3 (by simpa using hr)

theorem normalized_revenue_positive (f2 f3 : ℚ) (h2 : 0<f2) (h3 : 0<f3) :
    0 < 1+f2+f2*f3 := by
  have hp:=mul_pos h2 h3
  linarith

theorem aggregate_sound {e s y : String} {m : MarginMetric} {role : EpistemicRole}
    (v : QuarterMargins e s y m role) (g : RevenueGrowth e s y role) (a : ℚ)
    (h : aggregate v g = some a) :
    0<factor g.q2QoQ ∧ 0<factor g.q3QoQ ∧
      a=fromFactors (factor g.q2QoQ) (factor g.q3QoQ) v.q1 v.q2 v.q3 := by
  by_cases hv : 0<factor g.q2QoQ ∧ 0<factor g.q3QoQ
  · simp only [aggregate,if_pos hv,Option.some.injEq] at h
    exact ⟨hv.1,hv.2,h.symm⟩
  · simp [aggregate,hv] at h

theorem zero_second_quarter_rejected {e s y : String} {m : MarginMetric}
    {role : EpistemicRole} (v : QuarterMargins e s y m role) (g3 : ℚ) :
    aggregate v (⟨-100,g3,"constructed"⟩ : RevenueGrowth e s y role) = none := by
  norm_num [aggregate,factor]

end ResearchCore.AggregateMargins
