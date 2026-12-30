module
public import ResearchCore.ForecastRules

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.Scenarios
open ResearchCore.Finance ResearchCore.ForecastRules

/- Scope and factual/forecast identity are type parameters, not inferred truths. -/
inductive RevenueScope where | company | dataCenter
  deriving DecidableEq, Repr
structure Revenue (scope : RevenueScope) (role : EpistemicRole) where
  value : ℚ
  source : String
  deriving Repr

def shockLoss {s : RevenueScope} {r : EpistemicRole} (cut : ℚ) (x : Revenue s r) : Revenue s .assumption :=
  ⟨cut*x.value,x.source⟩
def remainder (base cut : ℚ) : ℚ := (1-cut)*base
def capturedRevenue (displaced captureFraction : ℚ) : ℚ := displaced*captureFraction
def guidanceChange {s : RevenueScope} (previous current : Revenue s .guidance) : ℚ :=
  current.value-previous.value
def gapFromActual {s : RevenueScope} (actual : Revenue s .sourceReportedHistorical)
    (guidance : Revenue s .guidance) : ℚ := guidance.value-actual.value

theorem loss_plus_remainder (base cut : ℚ) : cut*base+remainder base cut=base := by
  unfold remainder
  nlinarith
theorem capture_is_bounded (loss capture : ℚ) (hl : 0 ≤ loss) (hc0 : 0 ≤ capture) (hc1 : capture ≤ 1) :
    0 ≤ capturedRevenue loss capture ∧ capturedRevenue loss capture ≤ loss := by
  unfold capturedRevenue
  constructor
  · exact mul_nonneg hl hc0
  · nlinarith

/- Two CAGR bands cannot coexist when their compound factors contradict the
   same positive baseline and proportional endpoint shock. -/
theorem stressed_bands_incompatible
    (start baseline stressed cut blo bhi slo shi : ℚ) (years : ℕ)
    (hs : 0 < start) (hc : 0 ≤ 1-cut)
    (hrel : stressed = (1-cut)*baseline)
    (hgap : (1-cut)*(1+bhi)^years < (1+slo)^years) :
    ¬(CompoundBand start baseline years blo bhi ∧ CompoundBand start stressed years slo shi) := by
  rintro ⟨hb,ht⟩
  have upper := hb.2.2.2.2.2
  have lower := ht.2.2.2.2.1
  have bound := mul_le_mul_of_nonneg_left upper hc
  have gap := mul_lt_mul_of_pos_left hgap hs
  nlinarith

inductive SizeClass where | small | large
  deriving DecidableEq, Repr
structure SizeThresholds where
  small : ℚ
  large : ℚ
def buyThreshold (limits : SizeThresholds) : SizeClass → ℚ
  | .small => limits.small | .large => limits.large
def buy12 (limits : SizeThresholds) (size : SizeClass) (totalReturn : ℚ) : Prop := buyThreshold limits size < totalReturn
def hold12 (limits : SizeThresholds) (low : ℚ) (size : SizeClass) (totalReturn : ℚ) : Prop :=
  low ≤ totalReturn ∧ totalReturn ≤ buyThreshold limits size
def negativeAbove (low totalReturn : ℚ) : Prop := totalReturn < 0 ∧ low < totalReturn
def totalReturn (priceReturn dividendYield : ℚ) : ℚ := priceReturn+dividendYield

theorem price_upside_suffices_with_nonnegative_dividend
    (limits : SizeThresholds) (size : SizeClass) (priceReturn dividendYield : ℚ)
    (hp : buy12 limits size priceReturn) (hd : 0 ≤ dividendYield) :
    buy12 limits size (totalReturn priceReturn dividendYield) := by
  unfold buy12 totalReturn at *
  linarith
theorem negative_band_overlaps_hold (limits : SizeThresholds) (size : SizeClass) (low value : ℚ)
    (hv : value < 0) (hl : low < value) (ht : 0 ≤ buyThreshold limits size) :
    hold12 limits low size value ∧ negativeAbove low value := by
  exact ⟨⟨le_of_lt hl,le_trans (le_of_lt hv) ht⟩,hv,hl⟩

def inside (value low high : ℚ) : Prop := low ≤ value ∧ value ≤ high
theorem sum_interval_enclosure (base extra blo bhi elo ehi : ℚ)
    (hb : inside base blo bhi) (he : inside extra elo ehi) :
    inside (base+extra) (blo+elo) (bhi+ehi) := by
  rcases hb with ⟨hb1,hb2⟩
  rcases he with ⟨he1,he2⟩
  exact ⟨add_le_add hb1 he1,add_le_add hb2 he2⟩

end ResearchCore.Scenarios
