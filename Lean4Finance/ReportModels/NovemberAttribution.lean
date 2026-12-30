module
public import ReportModels.NovemberGlobal

@[expose] public section
set_option autoImplicit false
set_option maxHeartbeats 1400000
namespace ReportModels.NovemberAttribution
open ResearchCore.SourceAudit ResearchCore.GlobalThesis ReportModels.NovemberTable ReportModels.NovemberGlobal

/-- Cross-checks against NVIDIA FY26 results and DBS's earlier snapshot.
    The tests prove numerical compatibility, not the origin of any spreadsheet cell.
    All inputs except prices are USD millions or percentage points. -/
def growth (base output : ℚ) := (output / base - 1) * 100
def margin (sales profit : ℚ) := 100 * profit / sales

theorem capex_prior_base :
    inside 203 (1/20) (growth 1068 amounts.fy25.capex) ∧
    ¬ inside 203 (1/20) (growth amounts.fy24.capex amounts.fy25.capex) := by
  unfold inside
  decide +kernel

def sbc26 : ℚ := 261 + 6125

theorem sbc_witness :
    let adjusted := amounts.fy26.ebitda - sbc26
    adjusted = 133756 ∧
    inside (509/10) (1/20) (growth amounts.fy25.ebitda adjusted) ∧
    inside (619/10) (1/20) (margin amounts.fy26.sales adjusted) ∧
    ¬ inside (509/10) (1/20) (growth (amounts.fy25.ebitda - (178+4559)) adjusted) ∧
    ¬ inside 102 (1/20) (growth adjusted amounts.fy27.ebitda) := by
  unfold inside
  decide +kernel

theorem updated_basis_does_not_fix_gross :
    ¬ inside (1028/10) (1/20) (growth (amounts.fy26.gross-261) amounts.fy27.gross) := by
  unfold inside
  decide +kernel

/-- Even if both profit amounts are unknown, the displayed growth and two
    net margins cannot all describe the same pair at the displayed sales. -/
theorem net_ratios_without_profit (s t a b : ℚ)
    (hs : inside amounts.fy27.sales (1/2) s)
    (ht : inside amounts.fy28.sales (1/2) t)
    (ha : inside 55 (1/20) a) (hb : inside (543/10) (1/20) b) :
    s * a * (1 + (702/10+1/20)/100) < t * b := by
  unfold inside amounts at *
  have x := mul_le_mul hs.2 ha.2 (by linarith : 0 ≤ a) (by norm_num)
  have y := mul_le_mul ht.1 hb.1 (by norm_num) (by linarith : 0 ≤ t)
  linarith

inductive Basis where
  | reported
  | byGrowth
  | byMargin

def profit27 : Basis → ℚ
  | .reported => amounts.fy27.profit
  | .byGrowth => amounts.fy26.profit * (1 + 99/100)
  | .byMargin => amounts.fy27.sales * (55/100)

def profit28 (a : Basis) : Basis → ℚ
  | .reported => amounts.fy28.profit
  | .byGrowth => profit27 a * (1 + 702/1000)
  | .byMargin => amounts.fy28.sales * (543/1000)

/-- Incremental propagation. Keep the denominator from the original example
    fixed, without cancelling changed profits by inferring fresh shares. -/
def price (a b : Basis) (jan28 : ℚ) :=
  market.targetPE * ((profit27 a / 12 + profit28 a b - jan28) / smooth.shares)
def uniform (a b : Basis) := price a b (profit28 a b / 12)

theorem anchored :
    uniform .reported .reported = target market smooth ∧
    price .reported .reported edge.jan28 = target market edge := by
  decide +kernel

theorem nine_choices (a b : Basis) :
    20907/100 < uniform a b ∧ uniform a b < 21025/100 ∧
    Clears market.quote (uniform a b) market.small 0 ∧
    Clears market.quote (uniform a b) market.large 0 := by
  cases a <;> cases b <;> unfold Clears <;> decide +kernel

/-- Lower endpoints for the three interpretations in each fiscal year.
    The 2028 growth branch propagates the conservative 2027 lower bound. -/
theorem all_floors :
    232762 ≤ amounts.fy27.profit - 1/2 ∧
    232762 ≤ (amounts.fy26.profit - 1/2) * (1 + (99-1/20)/100) ∧
    232762 ≤ (amounts.fy27.sales - 1/2) * ((55-1/20)/100) ∧
    396000 ≤ amounts.fy28.profit - 1/2 ∧
    (396000 : ℚ) ≤ 232762 * (1 + (702/10 - 1/20)/100) ∧
    396000 ≤ (amounts.fy28.sales - 1/2) * ((543/10-1/20)/100) := by
  decide +kernel

theorem rounded_profit_floor (p27 p28 : ℚ) (a : 232762 ≤ p27) (b : 396000 ≤ p28) :
    Clears market.quote (market.targetPE * ((p27 + 11*p28)/12/smooth.shares)) market.small 0 := by
  have hs : smooth.shares = 1791976975/75318 := by decide +kernel
  unfold Clears
  rw [hs]
  norm_num [market,div_eq_mul_inv]
  linarith

theorem not_immune_at_boundary :
    ¬ Clears market.quote (price .reported .reported edge.jan28) market.large edge.dividend ∧
    Clears market.quote (price .reported .byMargin edge.jan28) market.large edge.dividend := by
  unfold Clears
  decide +kernel

theorem gross_growth_chain :
    let m := 100 * (amounts.fy26.gross * (1+1028/1000) * (1+692/1000)) / amounts.fy28.sales
    m < 72 ∧ 7199/100 < m := by
  decide +kernel

end ReportModels.NovemberAttribution
