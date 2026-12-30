module
public import ResearchCore.SourceMeasures
public import ResearchCore.IntervalArithmetic
public import Mathlib.Tactic.Ring

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.MarketShares
open ResearchCore.Finance ResearchCore.SourceMeasures
open ResearchCore.RoundedEvidence

/-- Numerator and denominator populations, unit and period are explicit indices. -/
structure Share (part whole unit period : String) (role : EpistemicRole) where
  percent : ℚ
  source : String
  nonnegative : 0 ≤ percent
  atMostHundred : percent ≤ 100

def portion {a b u p : String} {s : Scale} {rs rq : EpistemicRole}
    (share : Share a b u p rs) (total : CountQuantity b u p s rq) :
    CountQuantity a u p s .assumption :=
  ⟨total.value*(share.percent/100),share.source++";"++total.sourceAnchor⟩

def recoverTotal {a b u p : String} {s : Scale} {rs rq : EpistemicRole}
    (share : Share a b u p rs) (part : CountQuantity a u p s rq)
    (_positiveShare : 0 < share.percent) : CountQuantity b u p s .assumption :=
  ⟨part.value/(share.percent/100),part.sourceAnchor++";inverse denominator;"++share.source⟩

def compose {a b c u p : String} {ra rb : EpistemicRole}
    (ab : Share a b u p ra) (bc : Share b c u p rb) : Share a c u p .assumption :=
  ⟨ab.percent*bc.percent/100,ab.source++";"++bc.source,
   div_nonneg (mul_nonneg ab.nonnegative bc.nonnegative) (by norm_num),by
    apply (div_le_iff₀ (by norm_num : (0:ℚ)<100)).2
    exact mul_le_mul ab.atMostHundred bc.atMostHundred bc.nonnegative (by norm_num)⟩

theorem inverse_portion_identity {a b u p : String} {s : Scale} {rs rq : EpistemicRole}
    (share : Share a b u p rs) (part : CountQuantity a u p s rq) (hp : 0<share.percent) :
    (portion share (recoverTotal share part hp)).value = part.value := by
  have hn : share.percent/100 ≠ 0 := ne_of_gt (div_pos hp (by norm_num))
  simp [portion,recoverTotal,div_mul_cancel₀ _ hn]

theorem composition_value {a b c u p : String} {ra rb rq : EpistemicRole} {s : Scale}
    (ab : Share a b u p ra) (bc : Share b c u p rb) (total : CountQuantity c u p s rq) :
    (portion ab (portion bc total)).value = (portion (compose ab bc) total).value := by
  simp only [portion,compose]
  ring

theorem portion_le_total {a b u p : String} {s : Scale} {rs rq : EpistemicRole}
    (share : Share a b u p rs) (total : CountQuantity b u p s rq) (ht : 0≤total.value) :
    (portion share total).value ≤ total.value := by
  have h : share.percent/100 ≤ 1 := (div_le_one (by norm_num : (0:ℚ)<100)).2 share.atMostHundred
  simpa [portion] using mul_le_mul_of_nonneg_left h ht

def historicalCount {e u p : String} {s : Scale}
    (x : CountQuantity e u p s .sourceReportedHistorical) : ℚ := x.value

/-- A two-group weighted value, with no inference that prices stay fixed. -/
def mixValue (sharePercent high low : ℚ) : ℚ :=
  (sharePercent/100)*high+(1-sharePercent/100)*low

theorem fixed_price_mix_difference (p q high low : ℚ) :
    mixValue q high low-mixValue p high low = ((q-p)/100)*(high-low) := by
  unfold mixValue
  ring

theorem fixed_price_mix_monotone (p q high low : ℚ) (hp : p≤q) (hh : low≤high) :
    mixValue p high low ≤ mixValue q high low := by
  apply sub_nonneg.mp
  rw [fixed_price_mix_difference]
  exact mul_nonneg (div_nonneg (sub_nonneg.mpr hp) (by norm_num)) (sub_nonneg.mpr hh)

def residualBand (known total : Band) : Band :=
  ⟨total.lower-known.upper,total.upper-known.lower,by
    have hk := known.ordered
    have ht := total.ordered
    linarith⟩

theorem residual_encloses (known total : Band) (k t missing : ℚ)
    (hk : Includes known k) (ht : Includes total t) (hp : t=k+missing) :
    Includes (residualBand known total) missing := by
  rcases hk with ⟨hkl,hku⟩
  rcases ht with ⟨htl,htu⟩
  constructor <;> dsimp [residualBand] <;> linarith

def nonnegativeResidual (known total : Band) (h : 0≤(residualBand known total).upper) : Band :=
  ⟨max 0 (residualBand known total).lower,(residualBand known total).upper,
   max_le h (residualBand known total).ordered⟩

theorem nonnegative_residual_encloses (known total : Band)
    (h : 0≤(residualBand known total).upper) (k t missing : ℚ)
    (hk : Includes known k) (ht : Includes total t) (hp : t=k+missing) (hm : 0≤missing) :
    Includes (nonnegativeResidual known total h) missing := by
  have bounds := residual_encloses known total k t missing hk ht hp
  exact ⟨max_le hm bounds.1,bounds.2⟩

end ResearchCore.MarketShares
