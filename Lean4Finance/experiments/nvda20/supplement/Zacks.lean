import Std

namespace RatAudit

/- 单位：十亿美元（两位小数 → 半末位含端点）；比率一位小数百分数（含端点） -/

theorem endpoint_gap :
    (2215 / 1000 : Rat) < (925 / 10000 : Rat) * (30035 / 1000) := by decide +kernel

/-- 普遍界：盒内任意 E、R（含端点）都有 E ≤ 2.215 且 0.0925·R ≥ 0.0925·30.035 -/
theorem univ_box_bound : ∀ E R : Rat,
    2205 / 1000 ≤ E → E ≤ 2215 / 1000 →
    30035 / 1000 ≤ R → R ≤ 30045 / 1000 →
    E ≤ 2215 / 1000 ∧
      (925 / 10000 : Rat) * (30035 / 1000) ≤ (925 / 10000 : Rat) * R := by
  intro E R _ hE hRlo _
  have hpos : (0 : Rat) ≤ 925 / 10000 := by decide +kernel
  exact ⟨hE, Rat.mul_le_mul_of_nonneg_left hRlo hpos⟩

/-- 普遍结论：盒内不存在任何 E、R 使 E ≥ 9.25%·R，故无金额可调和 9.3% -/
theorem univ_no_reconcile : ∀ E R : Rat,
    2205 / 1000 ≤ E → E ≤ 2215 / 1000 →
    30035 / 1000 ≤ R → R ≤ 30045 / 1000 →
    ¬ ((925 / 10000 : Rat) * R ≤ E) := by
  intro E R _ hE hRlo _ hle
  have hpos : (0 : Rat) ≤ 925 / 10000 := by decide +kernel
  have hmono : (925 / 10000 : Rat) * (30035 / 1000) ≤ (925 / 10000 : Rat) * R :=
    Rat.mul_le_mul_of_nonneg_left hRlo hpos
  have hchain : (925 / 10000 : Rat) * (30035 / 1000) ≤ 2215 / 1000 :=
    Rat.le_trans hmono (Rat.le_trans hle hE)
  exact absurd hchain (by decide +kernel)

/-- 官方点（百万美元）：2,792 落在 30,040 的 [9.25%, 9.35%] 带内 -/
theorem official_point_consistent :
    (925 / 10000 : Rat) * 30040 ≤ 2792 ∧ (2792 : Rat) ≤ (935 / 10000) * 30040 := by
  exact ⟨by decide +kernel, by decide +kernel⟩

/-- 中心点差：30,040 × 9.3% − 2,792 = 1.72（百万美元） -/
theorem official_center_gap :
    ((30040 : Rat) * (93 / 1000)) - 2792 = 172 / 100 := by decide +kernel

/-- Zacks 中心点差：30.04 × 9.3% − 2.21 = 0.58372（十亿美元） -/
theorem zacks_center_gap :
    ((30040 / 1000 : Rat) * (93 / 1000)) - (2210 / 1000) = 58372 / 100000 := by decide +kernel

end RatAudit
