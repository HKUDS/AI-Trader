import Std

namespace NVDA_Audit

/-! 单位：金额=百万美元；比率=千分比(1000=100%)；EPS/股价=美分。
    来源：p.1 估计表；p.5 Q2实际；p.6 指引；p.7 估值。 -/

def rev2 := 30040        -- p.5 Q2 FY25 收入
def rev1 := 26044        -- p.1 Q1 FY25
def rev0 := 13507        -- p.1 Q2 FY24
def gm2 := 757           -- p.5 non-GAAP 毛利率
def opexPct2 := 93       -- p.5 opex/收入
def opexPct1 := 96       -- p.5 上一季
def opexPct0 := 136      -- p.5 去年同期
def opMgn2 := 664        -- p.5 营业利润率
def opInc2 := 19940      -- p.5 non-GAAP 营业利润
def opexClaim := 2210    -- p.5 "operating expenses ... $2.21 billion"
def gSeq := 1120         -- p.5 +12%
def gYoY := 1520         -- p.5 +52%
def netMgn2 := 564       -- p.6 净利率 56.4%
def netMgn1 := 585       -- p.6 环比 -210bps 反推
def netMgn0 := 499       -- p.6 同比 +650bps 反推
def eps2 := 68           -- p.1
def eps1 := 61           -- p.1
def eps0 := 27           -- p.1
def eps3c := 67          -- p.1 Q3 共识
def rev3c := 30579       -- p.1 Q3 共识收入
def gLo := 31850         -- p.6 32.5B -2%
def gmLo := 745          -- p.6 75% -50bps
def opex3 := 3000        -- p.6 指引 opex
def px := 11759          -- p.1
def pt := 12400          -- p.1
def mPT := 3981          -- p.7 39.81x
def fwd4 := 67+72+75+77  -- p.1 未来四季合计

def oxPct := rev2 * opexPct2 / 1000
def oxInc := (rev2 * gm2 - 1000 * opInc2) / 1000
def oxSeq := rev1 * opexPct1 * gSeq / 1000000
def oxYoY := rev0 * opexPct0 * gYoY / 1000000
def opInc1 := rev1 * 693 / 1000
def ni2 := rev2 * netMgn2 / 1000
def ni1 := rev1 * netMgn1 / 1000
def ni0 := rev0 * netMgn0 / 1000
def sh2 := ni2 * 100 / eps2
def sh1 := ni1 * 100 / eps1
def sh0 := ni0 * 100 / eps0
def opInc3Lo := gLo * gmLo / 1000 - opex3
def opMgn3Lo := opInc3Lo * 1000 / gLo
def reqNI := ni2 * eps3c / eps2
def eps3Lo := eps2 * gLo / rev2

-- 一般引理
theorem div1000_band (n : Nat) :
    1000 * (n / 1000) ≤ n ∧ n ≤ 1000 * (n / 1000) + 999 := by omega
theorem implied_opex_mono (r1 r2 p1 p2 : Nat) (hr : r1 ≤ r2) (hp : p1 ≤ p2) :
    r1 * p1 ≤ r2 * p2 := Nat.mul_le_mul hr hp
theorem outlier_robust (a b c : Nat) (h1 : a ≤ b) (h2 : b ≤ a + 20) (h3 : c + 501 ≤ a) :
    25 * (b - a) < a - c := by omega
theorem eps_rises_with_revenue (e r2 r3 : Nat) (h : r2 ≤ r3) : e * r2 ≤ e * r3 :=
  Nat.mul_le_mul_left e h

-- p.5：通过项（利润率恒等式、环比+10% 自洽）
theorem t_margin_identity : gm2 - opexPct2 = opMgn2 := by decide
theorem t_seq_opinc_10pct :
    110 * opInc1 ≤ 100 * opInc2 ∧ 100 * opInc2 < 111 * opInc1 := by decide

-- p.5：opex 四个独立锚点一致，声明值离群
theorem t_anchors_band :
    2790 ≤ oxPct ∧ oxPct ≤ 2810 ∧ 2790 ≤ oxInc ∧ oxInc ≤ 2810 ∧
    2790 ≤ oxSeq ∧ oxSeq ≤ 2810 ∧ 2790 ≤ oxYoY ∧ oxYoY ≤ 2810 := by decide
theorem t_claim_outlier :
    opexClaim + 500 ≤ oxPct ∧ opexClaim + 500 ≤ oxInc ∧
    opexClaim + 500 ≤ oxSeq ∧ opexClaim + 500 ≤ oxYoY := by decide
theorem t_claim_20pct_low :
    5 * 1000 * opexClaim ≤ 4 * rev2 * opexPct2 ∧
    5 * 1000 * opexClaim ≤ 4 * (rev2 * gm2 - 1000 * opInc2) := by decide
theorem t_identity_with_anchor :
    1000 * opInc2 + 1000 * oxInc ≤ rev2 * gm2 ∧
    rev2 * gm2 ≤ 1000 * opInc2 + 1000 * oxInc + 999 := by decide
theorem t_identity_breaks_with_claim :
    ¬ (1000 * opInc2 + 1000 * opexClaim ≤ rev2 * gm2 ∧
       rev2 * gm2 ≤ 1000 * opInc2 + 1000 * opexClaim + 999) := by decide

-- p.6/p.1：股数锚点一致 → 固定分母假设成立
theorem t_shares_agree :
    24900 ≤ sh2 ∧ sh2 ≤ 25000 ∧ 24900 ≤ sh1 ∧ sh1 ≤ 25000 ∧
    24900 ≤ sh0 ∧ sh0 ≤ 25000 := by decide

-- p.6：指引下限仍要求营业利润环比上升 3%~4%
theorem t_guidance_floor_rises : opInc2 < opInc3Lo := by decide
theorem t_guidance_growth :
    3 * opInc2 ≤ 100 * (opInc3Lo - opInc2) ∧
    100 * (opInc3Lo - opInc2) ≤ 4 * opInc2 := by decide

-- p.1 vs p.6：共识收入低于指引下限 3%~4%
theorem t_consensus_below_floor :
    rev3c < gLo ∧ 3 * gLo ≤ 100 * (gLo - rev3c) ∧
    100 * (gLo - rev3c) ≤ 4 * gLo := by decide

-- p.1：共识 EPS 在自身收入下自洽(-180bp)，在指引下限下需 ≥ -390bp
theorem t_req_margin_at_consensus_rev :
    rev3c * 545 / 1000 < reqNI ∧ reqNI ≤ rev3c * 546 / 1000 := by decide
theorem t_req_margin_at_guidance_floor :
    gLo * 524 / 1000 < reqNI ∧ reqNI ≤ gLo * 525 / 1000 := by decide
theorem t_compression_390bp : netMgn2 - 525 ≥ 39 := by decide
theorem t_op_to_net_gap_widens :
    opMgn2 - netMgn2 = 100 ∧ opMgn3Lo - 525 ≥ 125 ∧
    (opMgn3Lo - 525) - (opMgn2 - netMgn2) ≥ 25 := by decide
theorem t_eps_floor : 72 * rev2 ≤ eps2 * gLo ∧ eps2 * gLo < 73 * rev2 := by decide
theorem t_eps_floor_6pct_above : 100 * eps3c * rev2 ≤ 94 * eps2 * gLo := by decide

-- p.7：目标价倍数隐含 EPS 基数不可由 p.1 表复现
theorem t_pt_eps_base : mPT * 311 < pt * 100 ∧ pt * 100 ≤ mPT * 312 := by decide
theorem t_base_above_table_sum : 100 * fwd4 ≤ 94 * 311 := by decide
theorem t_pt_multiple_on_table :
    42 * 100 * fwd4 ≤ pt * 100 ∧ pt * 100 < 43 * 100 * fwd4 := by decide
theorem t_px_multiple_on_table :
    40 * 100 * fwd4 ≤ px * 100 ∧ px * 100 < 41 * 100 * fwd4 := by decide
theorem t_upside_5to6pct :
    5 * px ≤ 100 * (pt - px) ∧ 100 * (pt - px) < 6 * px := by decide

end NVDA_Audit
