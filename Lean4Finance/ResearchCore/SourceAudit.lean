module
public import Mathlib.Tactic.Linarith
public import Mathlib.Tactic.FieldSimp
public import Mathlib.Tactic.Ring

@[expose] public section
set_option autoImplicit false
namespace ResearchCore.SourceAudit

variable {W : Type}

def Forced (P C : W → Prop) : Prop :=
  (∃ w, P w) ∧ ∀ w, P w → C w

def OpenQuestion (P C : W → Prop) : Prop :=
  (∃ w, P w ∧ C w) ∧ (∃ w, P w ∧ ¬ C w)

theorem incompatible {P C : W → Prop} (h : OpenQuestion P C) : ¬ Forced P C := by
  obtain ⟨w, hw, hn⟩ := h.2
  exact fun f => hn (f.2 w hw)

/-- x is a base, y is the reported output, k is the factor (not percentage points).
    The three cells have separate half widths. Closed bounds are conservative for ties. -/
structure Cells where
  a : ℚ
  b : ℚ
  c : ℚ
  da : ℚ
  db : ℚ
  dc : ℚ

def inside (m d x : ℚ) : Prop := m - d ≤ x ∧ x ≤ m + d

def InBox (t : Cells) (x y k : ℚ) : Prop :=
  inside t.a t.da x ∧ inside t.b t.db y ∧ inside t.c t.dc k

def Feasible (t : Cells) : Prop := ∃ x y k, InBox t x y k ∧ y = x * k

def MinimalConflict (t : Cells) : Prop :=
  ¬ Feasible t ∧
  (∃ x y k, InBox t x y k) ∧
  (∃ x, 0 < x ∧ inside t.b t.db t.b ∧ inside t.c t.dc t.c ∧ t.b = x * t.c) ∧
  (∃ y, 0 < y ∧ inside t.a t.da t.a ∧ inside t.c t.dc t.c ∧ y = t.a * t.c) ∧
  (∃ k, 0 < k ∧ inside t.a t.da t.a ∧ inside t.b t.db t.b ∧ t.b = t.a * k)

def CorrectedFactor (t : Cells) (k : ℚ) : Prop :=
  ∃ x y, inside t.a t.da x ∧ inside t.b t.db y ∧ y = x * k

theorem restore (t : Cells) (ha : 0 < t.a) (da : 0 ≤ t.da) (db : 0 ≤ t.db) :
    CorrectedFactor t (t.b / t.a) := by
  refine ⟨t.a, t.b, ⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩, ?_⟩
  field_simp

theorem separated (t : Cells)
    (ha : 0 < t.a - t.da) (hb : 0 < t.b - t.db) (hc : 0 < t.c - t.dc)
    (da : 0 ≤ t.da) (db : 0 ≤ t.db) (dc : 0 ≤ t.dc)
    (sep : (t.a + t.da) * (t.c + t.dc) < t.b - t.db ∨
           t.b + t.db < (t.a - t.da) * (t.c - t.dc)) :
    MinimalConflict t := by
  have pa : 0 < t.a := by linarith
  have pb : 0 < t.b := by linarith
  have pc : 0 < t.c := by linarith
  have a : inside t.a t.da t.a := ⟨by linarith, by linarith⟩
  have b : inside t.b t.db t.b := ⟨by linarith, by linarith⟩
  have c : inside t.c t.dc t.c := ⟨by linarith, by linarith⟩
  refine ⟨?_, ⟨t.a, t.b, t.c, a, b, c⟩, ⟨t.b/t.c, div_pos pb pc, b, c, ?_⟩,
    ⟨t.a*t.c, mul_pos pa pc, a, c, rfl⟩, ⟨t.b/t.a, div_pos pb pa, a, b, ?_⟩⟩
  · rintro ⟨x,y,k,⟨⟨xl,xh⟩,⟨yl,yh⟩,kl,kh⟩,rfl⟩
    rcases sep with lo | hi
    · exact (not_lt_of_ge (le_trans yl (mul_le_mul xh kh (le_trans hc.le kl)
        (le_trans (le_trans ha.le xl) xh)))) lo
    · exact (not_lt_of_ge (le_trans (mul_le_mul xl kl hc.le (le_trans ha.le xl)) yh)) hi
  · field_simp
  · field_simp

/-- Price-only upside, with a positive but otherwise unreported reference-price ratio.
    r = new price / old price. No issuer mandate is inferred from the sign. -/
def Improves (old new r : ℚ) : Prop := old * r < new

theorem upside_iff (old new r : ℚ) (ho : 0 < old) :
    Improves old new r ↔ r < new / old := by
  rw [lt_div_iff₀ ho, mul_comm r]
  rfl

theorem comparable_prices (old new p0 p1 : ℚ) (h0 : 0 < p0) (h1 : 0 < p1) :
    old / p0 - 1 < new / p1 - 1 ↔ Improves old new (p1 / p0) := by
  unfold Improves
  rw [sub_lt_sub_iff_right, div_lt_div_iff₀ h0 h1, ← mul_div_assoc, div_lt_iff₀ h0]

theorem relative_gap (old new lo hi : ℚ) (hl : 0 < lo) (hh : 0 < hi) (hu : old * lo < new) (hd : new < old * hi) :
    OpenQuestion (fun r => 0 < r) (Improves old new) := by
  exact ⟨⟨lo,hl,hu⟩,⟨hi,hh,not_lt_of_ge hd.le⟩⟩

/-- q, t, d in matching USD/share, h expressed in percentage points. -/
def Clears (q t h d : ℚ) : Prop := q * (1 + h / 100) < t + d

theorem return_iff (q t h d : ℚ) (hq : 0 < q) :
    h < ((t + d) / q - 1) * 100 ↔ Clears q t h d := by
  unfold Clears
  have a : h < ((t + d) / q - 1) * 100 ↔ 1 + h/100 < (t+d)/q := by
    constructor <;> intro ht <;> linarith
  rw [a, lt_div_iff₀ hq, mul_comm]

theorem dividend_floor (q t h : ℚ) (hp : q * (1+h/100) < t) :
    Forced (fun d => 0 ≤ d) (Clears q t h) :=
  ⟨⟨0, le_rfl⟩, fun _ hd => lt_of_lt_of_le hp (le_add_of_nonneg_right hd)⟩

theorem value_iff (q multiple h d v : ℚ) (hm : 0 < multiple) :
    Clears q (multiple * v) h d ↔ (q * (1+h/100) - d) / multiple < v := by
  unfold Clears
  rw [div_lt_iff₀ hm, mul_comm v, sub_lt_iff_lt_add]

/-- Conditional on the fixed policy, price positivity and nonnegative dividends.
    The two cells are inclusion-minimal among subsets of this pair only. -/
def MinimalBuyPair (q t h dq dt : ℚ) : Prop :=
  (∃ p v d : ℚ, 0 < p ∧ 0 < v ∧ 0 ≤ d ∧ inside q dq p ∧ inside t dt v) ∧
  (∀ p v d, 0 < p → 0 < v → 0 ≤ d → inside q dq p → inside t dt v → Clears p v h d) ∧
  (∃ p v d : ℚ, 0 < p ∧ 0 < v ∧ 0 ≤ d ∧ inside q dq p ∧ ¬ Clears p v h d) ∧
  (∃ p v d : ℚ, 0 < p ∧ 0 < v ∧ 0 ≤ d ∧ inside t dt v ∧ ¬ Clears p v h d)

theorem robust_pair (q t h dq dt : ℚ) (hq : 0 < q) (ht : 0 < t) (hh : 0 ≤ h)
    (d1 : 0 ≤ dq) (d2 : 0 ≤ dt) (safe : (q+dq)*(1+h/100) < t-dt) :
    MinimalBuyPair q t h dq dt := by
  have inq : inside q dq q := ⟨by linarith,by linarith⟩
  have intp : inside t dt t := ⟨by linarith,by linarith⟩
  have flat (x : ℚ) (hx : 0 < x) : ¬ Clears x x h 0 := by
    unfold Clears
    nlinarith [mul_nonneg hx.le hh]
  refine ⟨⟨q,t,0,hq,ht,le_rfl,inq,intp⟩,?_,⟨q,q,0,hq,hq,le_rfl,inq,flat q hq⟩,
    ⟨t,t,0,ht,ht,le_rfl,intp,flat t ht⟩⟩
  intro p v d _ _ hd hp hv
  unfold Clears
  have hp' := mul_le_mul_of_nonneg_right hp.2 (by linarith : 0 ≤ 1+h/100)
  linarith [hv.1]

theorem margin_growth_iff (s0 s1 n0 n1 : ℚ) (hs : 0 < s0) (ht : 0 < s1) (hn : 0 < n0) :
    n0 / s0 < n1 / s1 ↔ s1 / s0 < n1 / n0 := by
  rw [div_lt_div_iff₀ hs ht, div_lt_div_iff₀ hs hn, mul_comm n0]

/-- Revisions on a comparable basis. Avoid assuming any old absolute level. -/
def revised (x pct : ℚ) : ℚ := x * (1 + pct/100)

theorem margin_ratio (sales profit ds dp : ℚ) (hs : 0 < sales) (_hd : 0 < 1 + ds/100) :
    revised profit dp / revised sales ds = profit / sales * ((1+dp/100)/(1+ds/100)) := by
  unfold revised
  field_simp

theorem flat_sales_lower_margin (sales old new : ℚ) (hs : 0 < sales) (cut : new < old) :
    new / sales < old / sales := (div_lt_div_iff_of_pos_right hs).mpr cut

/-- Supplemental mechanism only. Demand is order value at constant prices.
    The two inputs refer to the same incremental period. -/
def fulfill (orders capacity : ℚ) := min orders capacity

theorem orders_alone (base orders : ℚ) (ho : base < orders) :
    OpenQuestion (fun cap => base ≤ cap) (fun cap => base < fulfill orders cap) := by
  refine ⟨⟨orders, ho.le, ?_⟩, ⟨base,le_rfl,?_⟩⟩
  · simpa [fulfill] using ho
  · simp [fulfill, min_eq_right ho.le]

theorem delivery_repair (base orders : ℚ) (ho : base < orders) (capacity : ℚ) :
    base < fulfill orders capacity ↔ base < capacity := by
  simp [fulfill, lt_min_iff, ho]

theorem profit_repair (increment costs : ℚ) :
    0 < increment - costs ↔ costs < increment := sub_pos

end ResearchCore.SourceAudit
