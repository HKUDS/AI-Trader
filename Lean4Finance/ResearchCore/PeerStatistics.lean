module
public import ResearchCore.RoundedEvidence

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.PeerStatistics
open ResearchCore.Finance ResearchCore.RoundedEvidence

/- These contexts encode source labels, not independently adjudicated fiscal,
   accounting, return or sample definitions. Currency prices are not eligible
   peer-summary metrics in this API. -/
inductive Metric where | pe | pb | roe | performance
  deriving DecidableEq, Repr
structure Slice where
  cohort : String
  metric : Metric
  period : String
  asOfLiteral : String
  definitionBasis : String
  role : EpistemicRole
  deriving DecidableEq, Repr
structure Entry (context : Slice) where
  security : String
  value : Option ℚ
  source : String

def available {c : Slice} : List (Entry c) → List ℚ
  | [] => []
  | x::xs => match x.value with
    | none => available xs
    | some v => v :: available xs
def sumValues : List ℚ → ℚ
  | [] => 0
  | x::xs => x + sumValues xs
def meanValues : List ℚ → Option ℚ
  | [] => none
  | x::xs => some (sumValues (x::xs) / (xs.length+1 : Nat))
def mean {c : Slice} (xs : List (Entry c)) : Option ℚ := meanValues (available xs)
instance (actual displayed tolerance : ℚ) : Decidable (Within actual displayed tolerance) := by
  unfold Within; infer_instance

def addBand (a b : Band) : Band :=
  ⟨a.lower+b.lower,a.upper+b.upper,by have ha:=a.ordered; have hb:=b.ordered; linarith⟩
def sumBands : List Band → Band
  | [] => ⟨0,0,by rfl⟩
  | b::bs => addBand b (sumBands bs)
def divideBand (b : Band) (n : ℚ) (hn : 0 < n) : Band :=
  ⟨b.lower/n,b.upper/n,div_le_div_of_nonneg_right b.ordered (le_of_lt hn)⟩
def meanBands : List Band → Option Band
  | [] => none
  | b::bs => some (divideBand (sumBands (b::bs)) (bs.length+1 : Nat)
      (by exact_mod_cast Nat.succ_pos bs.length))

inductive Enclosed : List Band → List ℚ → Prop where
  | nil : Enclosed [] []
  | cons (b : Band) (x : ℚ) {bs : List Band} {xs : List ℚ} :
      Includes b x → Enclosed bs xs → Enclosed (b::bs) (x::xs)

theorem enclosed_length {bs : List Band} {xs : List ℚ} (h : Enclosed bs xs) : bs.length=xs.length := by
  induction h with
  | nil => rfl
  | cons b x _ _ ih => simp only [List.length_cons,ih]
theorem sum_encloses {bs : List Band} {xs : List ℚ} (h : Enclosed bs xs) :
    Includes (sumBands bs) (sumValues xs) := by
  induction h with
  | nil => simp [Includes,sumBands,sumValues]
  | cons b x hx _ ih =>
    rcases hx with ⟨hx0,hx1⟩; rcases ih with ⟨hi0,hi1⟩
    constructor <;> dsimp [Includes,sumBands,sumValues,addBand] <;> linarith
theorem divide_encloses (b : Band) (x n : ℚ) (hn : 0<n) (hx : Includes b x) :
    Includes (divideBand b n hn) (x/n) := by
  exact ⟨div_le_div_of_nonneg_right hx.1 (le_of_lt hn),div_le_div_of_nonneg_right hx.2 (le_of_lt hn)⟩

theorem mean_encloses {bs : List Band} {xs : List ℚ} {result : Band} {value : ℚ}
    (h : Enclosed bs xs) (hb : meanBands bs = some result) (hm : meanValues xs = some value) :
    Includes result value := by
  cases h with
  | nil => simp [meanBands] at hb
  | @cons b x bs xs hx ht =>
    have hlen := enclosed_length ht
    simp only [meanBands,Option.some.injEq] at hb
    simp only [meanValues,Option.some.injEq] at hm
    rw [← hlen] at hm
    subst result; subst value
    exact divide_encloses _ _ _ _ (sum_encloses (Enclosed.cons b x hx ht))

def Overlap (a b : Band) : Prop := a.lower ≤ b.upper ∧ b.lower ≤ a.upper
instance (a b : Band) : Decidable (Overlap a b) := by unfold Overlap; infer_instance
theorem shared_value_implies_overlap (a b : Band) (x : ℚ)
    (ha : Includes a x) (hb : Includes b x) : Overlap a b :=
  ⟨le_trans ha.1 hb.2,le_trans hb.1 ha.2⟩
theorem disjoint_excludes_shared_value (a b : Band) (h : ¬Overlap a b) :
    ¬ ∃ x, Includes a x ∧ Includes b x := by
  rintro ⟨x,ha,hb⟩
  exact h (shared_value_implies_overlap a b x ha hb)
theorem empty_sample_stays_missing : meanValues [] = none ∧ meanBands [] = none := by constructor <;> rfl

end ResearchCore.PeerStatistics
