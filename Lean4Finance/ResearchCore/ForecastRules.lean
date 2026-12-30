module
public import ResearchCore.Finance
public import Mathlib.Tactic.Linarith

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.ForecastRules

def CompoundBand (start finish : ℚ) (years : ℕ) (low high : ℚ) : Prop :=
  0 < start ∧ 0 < years ∧ 0 < 1+low ∧ low ≤ high ∧
  start*(1+low)^years ≤ finish ∧ finish ≤ start*(1+high)^years

def geographicRevenue (total sharePercent : ℚ) : ℚ := total*sharePercent/100
def absoluteBuy (threshold expectedReturn : ℚ) : Prop := threshold < expectedReturn
def relativeBuy (stockExpectedReturn industryExpectedReturn : ℚ) : Prop :=
  industryExpectedReturn < stockExpectedReturn

/- The caller supplies the observed bounds and period/rate interpretation. -/
theorem compound_band_incompatible_with_bounds
    (start finish floor ceiling low high : ℚ) (years : ℕ)
    (hs : floor ≤ start) (hf : finish ≤ ceiling)
    (hp : 0 ≤ (1+low)^years) (hgap : ceiling < floor*(1+low)^years) :
    ¬ CompoundBand start finish years low high := by
  intro h
  rcases h with ⟨_,_,_,_,hl,_⟩
  have scaled := mul_le_mul_of_nonneg_right hs hp
  linarith

theorem relative_rating_depends_on_benchmark (stock lowBenchmark highBenchmark : ℚ)
    (hlo : lowBenchmark < stock) (hhi : stock ≤ highBenchmark) :
    relativeBuy stock lowBenchmark ∧ ¬ relativeBuy stock highBenchmark := by
  exact ⟨hlo,not_lt.mpr hhi⟩

end ResearchCore.ForecastRules
