import Std

namespace NVDA_Audit

-- 单位：百万美元；增长率一律写成整数比（123 表示 123%）。
-- 来源：p7 "rising 133% to $111 billion"、"23% CAGR for the three years thereafter"、
--   "average annual DC growth of 10% thereafter"、"$11.8 billion ... 10% average annual"、
--   "$1.4 billion ... 20% CAGR"、"roughly 10% per year ... resulting in a 29% CAGR over the next decade"、
--   "GAAP gross margin rising to 75%"、"low-70% range"、"expansion to 62%"；
-- p16 预测表 "126,173" "172,946" "200,331" "78,547" "110,429" "28.04" "39.33" "2,489"；
-- p1 "949.50" "1,050.00" "0.90"；p3 "1,837.50" "525.00"；p21 "50% Discount" "75% Premium"；
-- p2 "at least $3 billion of incremental data center revenue"；p10/p12/p13 季度数据中心收入。

def dc25    : Int := 111000
def game25  : Int := 11800
def auto25  : Int := 1400
def tot25   : Int := 126173
def tot26   : Int := 172946
def tot27   : Int := 200331
def oi25    : Int := 78547
def oi26    : Int := 110429
def other25 : Int := tot25 - (dc25 + game25 + auto25)   -- 未单独披露分部

-- (A) 通过：p7 分部之和不超过 p16 总收入，残差为正且很小。
theorem fy25_residual_ok : 0 ≤ other25 ∧ other25 ≤ 3000 := by decide

-- (A') 通过：p7 "rising 133% to $111 billion" 与 FY2024 基数 $47.5B 相容。
theorem fy25_dc_growth_ok :
    dc25 * 100 ≥ 47500 * 233 ∧ dc25 * 100 < 47500 * 234 := by decide

-- (A'') 通过：p16 FY2025 "107.1%" 与 $60,922M 基数相容。
theorem fy25_total_growth_ok :
    tot25 * 1000 ≥ 60922 * 2071 ∧ tot25 * 1000 < 60922 * 2072 := by decide

-- (B) 近端不相容：缺口 = 1,958,570（千分位），即 $19,585.7M。
theorem fy26_gap_is_real :
    tot26 * 100 - (dc25 * 123 + game25 * 110 + auto25 * 120 + other25 * 110) = 1958570 := by decide

-- (B') 一般化：任何满足 p7 分部增速上限的分部组合都达不到 p16 的 FY2026 总收入。
theorem fy26_shortfall (dc26 g26 a26 o26 : Int)
    (h1 : dc26 * 100 ≤ 111000 * 123) (h2 : g26 * 100 ≤ 11800 * 110)
    (h3 : a26 * 100 ≤ 1400 * 120) (h4 : o26 * 100 ≤ 1973 * 110) :
    dc26 + g26 + a26 + o26 ≤ 172946 - 19586 := by omega

-- (B'') 等价表述：非 DC 分部按上限增长时，DC 须达 15,611,570/100 ≈ $156.1B（约 +40.6%，非 23%）。
theorem fy26_dc_must_grow_faster :
    tot26 * 100 - (game25 * 110 + auto25 * 120 + other25 * 110) = 15611570 := by decide

-- (B''') 同一缺口延续到 FY2027：13,717.77（万美元位以下略），即约 $13.7B。
theorem fy27_gap_is_real :
    tot27 * 10000 - (111000 * 123 * 123 + 11800 * 110 * 110 +
                     1400 * 120 * 120 + 1973 * 110 * 110) = 137177700 := by decide

-- (C) 十年不相容。全部量同乘 100^10。
--     path10：DC 3 年 23% + 1 个 blip 年按 0 增长 + 6 年 10%；其余分部按各自上限。
def path10 : Int :=
  dc25 * 123^3 * 110^6 * 100 + game25 * 110^10 + auto25 * 120^10 + other25 * 110^10
--     path10b：更宽松——把 blip 年也按 10% 增长（7 年 10%）。
def path10b : Int :=
  dc25 * 123^3 * 110^7 + game25 * 110^10 + auto25 * 120^10 + other25 * 110^10
def req25 : Int := tot25 * 129^10    -- 自 FY2025 起 29% CAGR 十年
def req24 : Int := 60922 * 129^10    -- 自 FY2024 起 29% CAGR 十年

theorem decade_gap_from_fy25 : path10 < req25 := by decide
theorem decade_gap_from_fy24 : path10 < req24 := by decide
theorem decade_gap_blip_lenient_fy25 : path10b < req25 := by decide
theorem decade_gap_blip_lenient_fy24 : path10b < req24 := by decide
theorem path10_under_30pct_of_req25  : 100 * path10  < 30 * req25 := by decide
theorem path10b_under_30pct_of_req25 : 100 * path10b < 30 * req25 := by decide

-- (D) 利润率条件：营业费用 = 收入×毛利率 − 营业利润（均同乘 100）。
theorem opex25_at_gm75 : 75 * tot25 - 100 * oi25 = 1608275 := by decide

theorem opex26_bounds (g : Int) (h1 : 70 ≤ g) (h2 : g ≤ 75) :
    1063320 ≤ g * 172946 - 100 * 110429 ∧
    g * 172946 - 100 * 110429 ≤ 1928050 := by omega

theorem opex26_at_gm72_below_fy25 :
    72 * 172946 - 100 * oi26 < 75 * tot25 - 100 * oi25 := by decide

theorem fy26_revenue_up_37pct : 100 * tot26 > 137 * tot25 := by decide

-- (E) 通过：p7 "37 times"/"27 times" 与 p16 每股 28.04/39.33（分）相容。
theorem fv_multiples_ok :
    2804 * 37 ≤ 105000 ∧ 105000 < 2804 * 38 ∧
    3933 * 26 ≤ 105000 ∧ 105000 < 3933 * 27 := by decide

-- (F) 通过：p1 "0.90" 与 p3 星级阈值（p21：Very High 50% 折价 / 75% 溢价）。
theorem price_fve_ok : 105000 * 90 ≤ 94950 * 100 ∧ 94950 * 100 < 105000 * 91 := by decide
theorem star_thresholds_ok : 52500 = 105000 / 2 ∧ 183750 * 100 = 105000 * 175 := by decide

-- (G) 通过：p2 "at least $3 billion"（p10、p12、p13 季度数）。
theorem dc_increments_ok :
    3000 ≤ 22600 - 18400 ∧ 3000 ≤ 18400 - 14500 ∧ 3000 ≤ 14500 - 10300 := by decide

-- (H) 轻微：p7 "roughly $2.5 trillion" 低于按隐含股数或 p16 股数计算的股权价值，但在 5% 内。
theorem equity_value_within_tolerance :
    2500000 < 1050 * 2471 ∧ 1050 * 2471 ≤ 2625000 ∧
    2500000 < 1050 * 2489 ∧ 1050 * 2489 ≤ 2625000 := by decide

end NVDA_Audit
