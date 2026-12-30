module
public import ResearchCore.PeerStatistics
public import Mathlib.Tactic.Ring

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.IntervalArithmetic
open ResearchCore.Finance ResearchCore.RoundedEvidence

def product (a b : Band) (ha : 0≤a.lower) (hb : 0≤b.lower) : Band :=
  ⟨a.lower*b.lower,a.upper*b.upper,
    mul_le_mul a.ordered b.ordered hb (le_trans ha a.ordered)⟩
def quotient (n d : Band) (hn : 0≤n.lower) (hd : 0<d.lower) : Band :=
  ⟨n.lower/d.upper,n.upper/d.lower,by
    apply (div_le_div_iff₀ (lt_of_lt_of_le hd d.ordered) hd).2
    exact mul_le_mul n.ordered d.ordered (le_of_lt hd) (le_trans hn n.ordered)⟩
def affine (b : Band) (scale offset : ℚ) (hs : 0≤scale) : Band :=
  ⟨scale*b.lower+offset,scale*b.upper+offset,
    by have h := mul_le_mul_of_nonneg_left b.ordered hs; linarith⟩

theorem product_encloses (a b : Band) (ha : 0≤a.lower) (hb : 0≤b.lower)
    (x y : ℚ) (hx : Includes a x) (hy : Includes b y) :
    Includes (product a b ha hb) (x*y) := by
  exact ⟨mul_le_mul hx.1 hy.1 hb (le_trans ha hx.1),
    mul_le_mul hx.2 hy.2 (le_trans hb hy.1) (le_trans ha a.ordered)⟩
theorem quotient_encloses (n d : Band) (hn : 0≤n.lower) (hd : 0<d.lower)
    (x y : ℚ) (hx : Includes n x) (hy : Includes d y) :
    Includes (quotient n d hn hd) (x/y) := by
  have hY : 0<y := lt_of_lt_of_le hd hy.1
  constructor
  · apply (div_le_div_iff₀ (lt_of_lt_of_le hd d.ordered) hY).2
    exact le_trans (mul_le_mul_of_nonneg_right hx.1 (le_of_lt hY))
      (mul_le_mul_of_nonneg_left hy.2 (le_trans hn hx.1))
  · apply (div_le_div_iff₀ hY hd).2
    exact le_trans (mul_le_mul_of_nonneg_right hx.2 (le_of_lt hd))
      (mul_le_mul_of_nonneg_left hy.1 (le_trans hn n.ordered))
theorem affine_encloses (b : Band) (scale offset : ℚ) (hs : 0≤scale)
    (x : ℚ) (hx : Includes b x) : Includes (affine b scale offset hs) (scale*x+offset) := by
  have lo := mul_le_mul_of_nonneg_left hx.1 hs
  have hi := mul_le_mul_of_nonneg_left hx.2 hs
  constructor <;> dsimp [Includes,affine] <;> linarith

structure Measure (scope metric unit : String) (year : Nat) (role : EpistemicRole) where
  value : Band
  source : String
def annualGrowth {s m u : String} {year : Nat} {a b : EpistemicRole}
    (previous : Measure s m u year a) (current : Measure s m u (year+1) b)
    (hp : 0<previous.value.lower) (hc : 0≤current.value.lower) :
    Measure s ("growth of "++m) "percent" (year+1) .assumption :=
  ⟨affine (quotient current.value previous.value hc hp) 100 (-100) (by norm_num),previous.source++";"++current.source⟩
def historicalBand {s m u : String} {year : Nat}
    (x : Measure s m u year .sourceReportedHistorical) : Band := x.value

theorem annualGrowth_encloses {s m u : String} {year : Nat} {a b : EpistemicRole}
    (previous : Measure s m u year a) (current : Measure s m u (year+1) b)
    (hp : 0<previous.value.lower) (hc : 0≤current.value.lower)
    (x y : ℚ) (hx : Includes previous.value x) (hy : Includes current.value y) :
    Includes (annualGrowth previous current hp hc).value (growthPercent x y) := by
  have h := affine_encloses (quotient current.value previous.value hc hp) 100 (-100) (by norm_num)
    (y/x) (quotient_encloses current.value previous.value hc hp y x hy hx)
  have equal : growthPercent x y = 100*(y/x)+(-100) := by unfold growthPercent; ring
  rw [equal]
  exact h

/- A disjoint/exhaustive partition is an explicit premise, never inferred from
   a missing table cell. The unknown contribution remains nonnegative. -/
theorem unknown_mass_bounded (known total : Band) (k t missing : ℚ)
    (hk : Includes known k) (ht : Includes total t) (hm : 0≤missing)
    (partition : t=k+missing) : 0≤missing ∧ missing≤total.upper-known.lower := by
  constructor
  · exact hm
  · have hkl:=hk.1; have htu:=ht.2; linarith
theorem known_excess_excludes_partition (known total : Band)
    (hgap : total.upper<known.lower) :
    ¬∃ k t missing, Includes known k ∧ Includes total t ∧ 0≤missing ∧ t=k+missing := by
  rintro ⟨k,t,missing,hk,ht,hm,hp⟩
  have bound := (unknown_mass_bounded known total k t missing hk ht hm hp).2
  linarith

end ResearchCore.IntervalArithmetic
