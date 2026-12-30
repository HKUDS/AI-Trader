module
public import ResearchCore.IntervalArithmetic

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.GrowthPaths
open ResearchCore.Finance ResearchCore.RoundedEvidence ResearchCore.IntervalArithmetic

def factor (rate : Band) : Band := affine rate (1/100) 1 (by norm_num)

def next {s m u : String} {year : Nat} {r1 r2 : EpistemicRole}
    (start : Measure s m u year r1)
    (rate : Measure s "annual growth" "percent" (year+1) r2)
    (hs : 0≤start.value.lower) (hr : 0≤(factor rate.value).lower) :
    Measure s m u (year+1) .assumption :=
  ⟨product start.value (factor rate.value) hs hr,start.source++";"++rate.source⟩

theorem next_encloses {s m u : String} {year : Nat} {r1 r2 : EpistemicRole}
    (start : Measure s m u year r1)
    (rate : Measure s "annual growth" "percent" (year+1) r2)
    (hs : 0≤start.value.lower) (hr : 0≤(factor rate.value).lower)
    (x g : ℚ) (hx : Includes start.value x) (hg : Includes rate.value g) :
    Includes (next start rate hs hr).value (x*(1+g/100)) := by
  have hf := affine_encloses rate.value (1/100) 1 (by norm_num) g hg
  have eqn : (1/100:ℚ)*g+1 = 1+g/100 := by ring
  rw [eqn] at hf
  exact product_encloses start.value (factor rate.value) hs hr x (1+g/100) hx hf

/-- Normalization requires a nonnegative explicit unit multiplier. -/
def rescale {s m u : String} {year : Nat} {r : EpistemicRole}
    (x : Measure s m u year r) (targetUnit : String) (multiplier : ℚ) (h : 0≤multiplier) :
    Measure s m targetUnit year .assumption :=
  ⟨affine x.value multiplier 0 h,x.source++";explicit unit conversion"⟩

theorem rescale_encloses {s m u : String} {year : Nat} {r : EpistemicRole}
    (x : Measure s m u year r) (target : String) (multiplier : ℚ) (h : 0≤multiplier)
    (v : ℚ) (hv : Includes x.value v) :
    Includes (rescale x target multiplier h).value (multiplier*v) := by
  simpa [rescale] using affine_encloses x.value multiplier 0 h v hv

end ResearchCore.GrowthPaths
