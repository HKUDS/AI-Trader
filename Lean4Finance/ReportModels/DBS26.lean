module
public import ResearchCore.Finance

@[expose] public section
set_option autoImplicit false
namespace ReportModels.DBS26
open ResearchCore.Finance
-- Interpretation SHA256: 9b3161e74b5841498a13ad72b17852b1d8b8ff6654446b96c1288f44dd9903a1
-- Source SHA256: 45c24f501aad0d4db812470e0cc1f052ce691e7ea4b89f95b05e8a9864602abd
-- Conditional checks of displayed cells, not source truth or future outcomes.
def DBS26_revenue_FY2024_context : Context := ⟨"NVIDIA", "revenue", "source_label_only_definition_unresolved", "FY2024(A); FY Apr unresolved", .usd, .million⟩
def DBS26_revenue_FY2024 : Quantity DBS26_revenue_FY2024_context .sourceReportedHistorical := ⟨(60922 / 1 : ℚ), "DBS26:p2:t09b0458e1224"⟩

def DBS26_revenue_FY2025_context : Context := ⟨"NVIDIA", "revenue", "source_label_only_definition_unresolved", "FY2025(A); FY Apr unresolved", .usd, .million⟩
def DBS26_revenue_FY2025 : Quantity DBS26_revenue_FY2025_context .sourceReportedHistorical := ⟨(130497 / 1 : ℚ), "DBS26:p2:tc873378bcc6e"⟩

def DBS26_revenue_FY2026_context : Context := ⟨"NVIDIA", "revenue", "source_label_only_definition_unresolved", "FY2026(A); FY Apr unresolved", .usd, .million⟩
def DBS26_revenue_FY2026 : Quantity DBS26_revenue_FY2026_context .sourceReportedHistorical := ⟨(215938 / 1 : ℚ), "DBS26:p2:t8f9cb65d57e6"⟩

def DBS26_revenue_FY2027_context : Context := ⟨"NVIDIA", "revenue", "source_label_only_definition_unresolved", "FY2027(F); FY Apr unresolved", .usd, .million⟩
def DBS26_revenue_FY2027 : Quantity DBS26_revenue_FY2027_context .forecast := ⟨(392144 / 1 : ℚ), "DBS26:p2:ted88218a5ac9"⟩

def DBS26_gross_profit_FY2024_context : Context := ⟨"NVIDIA", "gross_profit", "source_label_only_definition_unresolved", "FY2024(A); FY Apr unresolved", .usd, .million⟩
def DBS26_gross_profit_FY2024 : Quantity DBS26_gross_profit_FY2024_context .sourceReportedHistorical := ⟨(44958 / 1 : ℚ), "DBS26:p2:t2e43b280aef6"⟩

def DBS26_gross_profit_FY2025_context : Context := ⟨"NVIDIA", "gross_profit", "source_label_only_definition_unresolved", "FY2025(A); FY Apr unresolved", .usd, .million⟩
def DBS26_gross_profit_FY2025 : Quantity DBS26_gross_profit_FY2025_context .sourceReportedHistorical := ⟨(98505 / 1 : ℚ), "DBS26:p2:t18b517975d81"⟩

def DBS26_gross_profit_FY2026_context : Context := ⟨"NVIDIA", "gross_profit", "source_label_only_definition_unresolved", "FY2026(A); FY Apr unresolved", .usd, .million⟩
def DBS26_gross_profit_FY2026 : Quantity DBS26_gross_profit_FY2026_context .sourceReportedHistorical := ⟨(153994 / 1 : ℚ), "DBS26:p2:t187deb6d7e37"⟩

def DBS26_gross_profit_FY2027_context : Context := ⟨"NVIDIA", "gross_profit", "source_label_only_definition_unresolved", "FY2027(F); FY Apr unresolved", .usd, .million⟩
def DBS26_gross_profit_FY2027 : Quantity DBS26_gross_profit_FY2027_context .forecast := ⟨(294571 / 1 : ℚ), "DBS26:p2:t56f6ed51d7d0"⟩

def DBS26_ebitda_FY2024_context : Context := ⟨"NVIDIA", "ebitda", "source_label_only_definition_unresolved", "FY2024(A); FY Apr unresolved", .usd, .million⟩
def DBS26_ebitda_FY2024 : Quantity DBS26_ebitda_FY2024_context .sourceReportedHistorical := ⟨(38642 / 1 : ℚ), "DBS26:p2:tf068120df8d9"⟩

def DBS26_ebitda_FY2025_context : Context := ⟨"NVIDIA", "ebitda", "source_label_only_definition_unresolved", "FY2025(A); FY Apr unresolved", .usd, .million⟩
def DBS26_ebitda_FY2025 : Quantity DBS26_ebitda_FY2025_context .sourceReportedHistorical := ⟨(88652 / 1 : ℚ), "DBS26:p2:tf5f9d61c14eb"⟩

def DBS26_ebitda_FY2026_context : Context := ⟨"NVIDIA", "ebitda", "source_label_only_definition_unresolved", "FY2026(A); FY Apr unresolved", .usd, .million⟩
def DBS26_ebitda_FY2026 : Quantity DBS26_ebitda_FY2026_context .sourceReportedHistorical := ⟨(140141 / 1 : ℚ), "DBS26:p2:tdf6a3cb42c78"⟩

def DBS26_ebitda_FY2027_context : Context := ⟨"NVIDIA", "ebitda", "source_label_only_definition_unresolved", "FY2027(F); FY Apr unresolved", .usd, .million⟩
def DBS26_ebitda_FY2027 : Quantity DBS26_ebitda_FY2027_context .forecast := ⟨(263636 / 1 : ℚ), "DBS26:p2:t63cc3f7de762"⟩

def DBS26_net_profit_FY2024_context : Context := ⟨"NVIDIA", "net_profit", "source_label_only_definition_unresolved", "FY2024(A); FY Apr unresolved", .usd, .million⟩
def DBS26_net_profit_FY2024 : Quantity DBS26_net_profit_FY2024_context .sourceReportedHistorical := ⟨(32312 / 1 : ℚ), "DBS26:p2:tfa77c7fe902e"⟩

def DBS26_net_profit_FY2025_context : Context := ⟨"NVIDIA", "net_profit", "source_label_only_definition_unresolved", "FY2025(A); FY Apr unresolved", .usd, .million⟩
def DBS26_net_profit_FY2025 : Quantity DBS26_net_profit_FY2025_context .sourceReportedHistorical := ⟨(74266 / 1 : ℚ), "DBS26:p2:ta2e80255ed18"⟩

def DBS26_net_profit_FY2026_context : Context := ⟨"NVIDIA", "net_profit", "source_label_only_definition_unresolved", "FY2026(A); FY Apr unresolved", .usd, .million⟩
def DBS26_net_profit_FY2026 : Quantity DBS26_net_profit_FY2026_context .sourceReportedHistorical := ⟨(116996 / 1 : ℚ), "DBS26:p2:t078e8af3d7e4"⟩

def DBS26_net_profit_FY2027_context : Context := ⟨"NVIDIA", "net_profit", "source_label_only_definition_unresolved", "FY2027(F); FY Apr unresolved", .usd, .million⟩
def DBS26_net_profit_FY2027 : Quantity DBS26_net_profit_FY2027_context .forecast := ⟨(217170 / 1 : ℚ), "DBS26:p2:t735f72ba8cf8"⟩

def DBS26_free_cash_flow_FY2024_context : Context := ⟨"NVIDIA", "free_cash_flow", "source_label_only_definition_unresolved", "FY2024(A); FY Apr unresolved", .usd, .million⟩
def DBS26_free_cash_flow_FY2024 : Quantity DBS26_free_cash_flow_FY2024_context .sourceReportedHistorical := ⟨(27021 / 1 : ℚ), "DBS26:p2:t45f9a95ecddf"⟩

def DBS26_free_cash_flow_FY2025_context : Context := ⟨"NVIDIA", "free_cash_flow", "source_label_only_definition_unresolved", "FY2025(A); FY Apr unresolved", .usd, .million⟩
def DBS26_free_cash_flow_FY2025 : Quantity DBS26_free_cash_flow_FY2025_context .sourceReportedHistorical := ⟨(60853 / 1 : ℚ), "DBS26:p2:t06bc2bfdadec"⟩

def DBS26_free_cash_flow_FY2026_context : Context := ⟨"NVIDIA", "free_cash_flow", "source_label_only_definition_unresolved", "FY2026(A); FY Apr unresolved", .usd, .million⟩
def DBS26_free_cash_flow_FY2026 : Quantity DBS26_free_cash_flow_FY2026_context .sourceReportedHistorical := ⟨(96677 / 1 : ℚ), "DBS26:p2:td88dc8a9c55b"⟩

def DBS26_free_cash_flow_FY2027_context : Context := ⟨"NVIDIA", "free_cash_flow", "source_label_only_definition_unresolved", "FY2027(F); FY Apr unresolved", .usd, .million⟩
def DBS26_free_cash_flow_FY2027 : Quantity DBS26_free_cash_flow_FY2027_context .forecast := ⟨(197713 / 1 : ℚ), "DBS26:p2:t92b658305d37"⟩

def DBS26_capital_expenditure_FY2024_context : Context := ⟨"NVIDIA", "capital_expenditure", "source_label_only_definition_unresolved", "FY2024(A); FY Apr unresolved", .usd, .million⟩
def DBS26_capital_expenditure_FY2024 : Quantity DBS26_capital_expenditure_FY2024_context .sourceReportedHistorical := ⟨(1068 / 1 : ℚ), "DBS26:p2:tdff440a24a71"⟩

def DBS26_capital_expenditure_FY2025_context : Context := ⟨"NVIDIA", "capital_expenditure", "source_label_only_definition_unresolved", "FY2025(A); FY Apr unresolved", .usd, .million⟩
def DBS26_capital_expenditure_FY2025 : Quantity DBS26_capital_expenditure_FY2025_context .sourceReportedHistorical := ⟨(3236 / 1 : ℚ), "DBS26:p2:t8a82a024d3c9"⟩

def DBS26_capital_expenditure_FY2026_context : Context := ⟨"NVIDIA", "capital_expenditure", "source_label_only_definition_unresolved", "FY2026(A); FY Apr unresolved", .usd, .million⟩
def DBS26_capital_expenditure_FY2026 : Quantity DBS26_capital_expenditure_FY2026_context .sourceReportedHistorical := ⟨(6042 / 1 : ℚ), "DBS26:p2:te6256a49a74b"⟩

def DBS26_capital_expenditure_FY2027_context : Context := ⟨"NVIDIA", "capital_expenditure", "source_label_only_definition_unresolved", "FY2027(F); FY Apr unresolved", .usd, .million⟩
def DBS26_capital_expenditure_FY2027 : Quantity DBS26_capital_expenditure_FY2027_context .forecast := ⟨(8391 / 1 : ℚ), "DBS26:p2:t07bd3ef10b0d"⟩

-- DBS26:calc:revenue_growth:2025; assumptions remain in immutable interpretation JSON.
theorem DBS26_calc_revenue_growth_2025_exec : evaluateGrowthTyped DBS26_revenue_FY2024 DBS26_revenue_FY2025 (by decide) = some (3478750 / 30461 : ℚ) := by
  norm_num [evaluateGrowthTyped, evaluateRatio, growthPercent, ratioPercent, DBS26_revenue_FY2024, DBS26_revenue_FY2025, DBS26_revenue_FY2024_context, DBS26_revenue_FY2025_context]
theorem DBS26_calc_revenue_growth_2025 : Within (growthPercent (60922 / 1 : ℚ) (130497 / 1 : ℚ)) (571 / 5 : ℚ) (1 / 20 : ℚ) := by
  norm_num [Within, growthPercent, ratioPercent, abs_of_nonneg, abs_of_nonpos]

-- DBS26:calc:revenue_growth:2026; assumptions remain in immutable interpretation JSON.
theorem DBS26_calc_revenue_growth_2026_exec : evaluateGrowthTyped DBS26_revenue_FY2025 DBS26_revenue_FY2026 (by decide) = some (8544100 / 130497 : ℚ) := by
  norm_num [evaluateGrowthTyped, evaluateRatio, growthPercent, ratioPercent, DBS26_revenue_FY2025, DBS26_revenue_FY2026, DBS26_revenue_FY2025_context, DBS26_revenue_FY2026_context]
theorem DBS26_calc_revenue_growth_2026 : Within (growthPercent (130497 / 1 : ℚ) (215938 / 1 : ℚ)) (131 / 2 : ℚ) (1 / 20 : ℚ) := by
  norm_num [Within, growthPercent, ratioPercent, abs_of_nonneg, abs_of_nonpos]

-- DBS26:calc:revenue_growth:2027; assumptions remain in immutable interpretation JSON.
theorem DBS26_calc_revenue_growth_2027_exec : evaluateGrowthTyped DBS26_revenue_FY2026 DBS26_revenue_FY2027 (by decide) = some (8810300 / 107969 : ℚ) := by
  norm_num [evaluateGrowthTyped, evaluateRatio, growthPercent, ratioPercent, DBS26_revenue_FY2026, DBS26_revenue_FY2027, DBS26_revenue_FY2026_context, DBS26_revenue_FY2027_context]
theorem DBS26_calc_revenue_growth_2027 : ¬ Within (growthPercent (215938 / 1 : ℚ) (392144 / 1 : ℚ)) (406 / 5 : ℚ) (1 / 20 : ℚ) := by
  norm_num [Within, growthPercent, ratioPercent, abs_of_nonneg, abs_of_nonpos]

-- DBS26:calc:gross_profit_growth:2025; assumptions remain in immutable interpretation JSON.
theorem DBS26_calc_gross_profit_growth_2025_exec : evaluateGrowthTyped DBS26_gross_profit_FY2024 DBS26_gross_profit_FY2025 (by decide) = some (892450 / 7493 : ℚ) := by
  norm_num [evaluateGrowthTyped, evaluateRatio, growthPercent, ratioPercent, DBS26_gross_profit_FY2024, DBS26_gross_profit_FY2025, DBS26_gross_profit_FY2024_context, DBS26_gross_profit_FY2025_context]
theorem DBS26_calc_gross_profit_growth_2025 : Within (growthPercent (44958 / 1 : ℚ) (98505 / 1 : ℚ)) (1191 / 10 : ℚ) (1 / 20 : ℚ) := by
  norm_num [Within, growthPercent, ratioPercent, abs_of_nonneg, abs_of_nonpos]

-- DBS26:calc:gross_profit_growth:2026; assumptions remain in immutable interpretation JSON.
theorem DBS26_calc_gross_profit_growth_2026_exec : evaluateGrowthTyped DBS26_gross_profit_FY2025 DBS26_gross_profit_FY2026 (by decide) = some (1109780 / 19701 : ℚ) := by
  norm_num [evaluateGrowthTyped, evaluateRatio, growthPercent, ratioPercent, DBS26_gross_profit_FY2025, DBS26_gross_profit_FY2026, DBS26_gross_profit_FY2025_context, DBS26_gross_profit_FY2026_context]
theorem DBS26_calc_gross_profit_growth_2026 : Within (growthPercent (98505 / 1 : ℚ) (153994 / 1 : ℚ)) (563 / 10 : ℚ) (1 / 20 : ℚ) := by
  norm_num [Within, growthPercent, ratioPercent, abs_of_nonneg, abs_of_nonpos]

-- DBS26:calc:gross_profit_growth:2027; assumptions remain in immutable interpretation JSON.
theorem DBS26_calc_gross_profit_growth_2027_exec : evaluateGrowthTyped DBS26_gross_profit_FY2026 DBS26_gross_profit_FY2027 (by decide) = some (7028850 / 76997 : ℚ) := by
  norm_num [evaluateGrowthTyped, evaluateRatio, growthPercent, ratioPercent, DBS26_gross_profit_FY2026, DBS26_gross_profit_FY2027, DBS26_gross_profit_FY2026_context, DBS26_gross_profit_FY2027_context]
theorem DBS26_calc_gross_profit_growth_2027 : ¬ Within (growthPercent (153994 / 1 : ℚ) (294571 / 1 : ℚ)) (446 / 5 : ℚ) (1 / 20 : ℚ) := by
  norm_num [Within, growthPercent, ratioPercent, abs_of_nonneg, abs_of_nonpos]

-- DBS26:calc:ebitda_growth:2025; assumptions remain in immutable interpretation JSON.
theorem DBS26_calc_ebitda_growth_2025_exec : evaluateGrowthTyped DBS26_ebitda_FY2024 DBS26_ebitda_FY2025 (by decide) = some (2500500 / 19321 : ℚ) := by
  norm_num [evaluateGrowthTyped, evaluateRatio, growthPercent, ratioPercent, DBS26_ebitda_FY2024, DBS26_ebitda_FY2025, DBS26_ebitda_FY2024_context, DBS26_ebitda_FY2025_context]
theorem DBS26_calc_ebitda_growth_2025 : Within (growthPercent (38642 / 1 : ℚ) (88652 / 1 : ℚ)) (647 / 5 : ℚ) (1 / 20 : ℚ) := by
  norm_num [Within, growthPercent, ratioPercent, abs_of_nonneg, abs_of_nonpos]

-- DBS26:calc:ebitda_growth:2026; assumptions remain in immutable interpretation JSON.
theorem DBS26_calc_ebitda_growth_2026_exec : evaluateGrowthTyped DBS26_ebitda_FY2025 DBS26_ebitda_FY2026 (by decide) = some (1287225 / 22163 : ℚ) := by
  norm_num [evaluateGrowthTyped, evaluateRatio, growthPercent, ratioPercent, DBS26_ebitda_FY2025, DBS26_ebitda_FY2026, DBS26_ebitda_FY2025_context, DBS26_ebitda_FY2026_context]
theorem DBS26_calc_ebitda_growth_2026 : Within (growthPercent (88652 / 1 : ℚ) (140141 / 1 : ℚ)) (581 / 10 : ℚ) (1 / 20 : ℚ) := by
  norm_num [Within, growthPercent, ratioPercent, abs_of_nonneg, abs_of_nonpos]

-- DBS26:calc:ebitda_growth:2027; assumptions remain in immutable interpretation JSON.
theorem DBS26_calc_ebitda_growth_2027_exec : evaluateGrowthTyped DBS26_ebitda_FY2026 DBS26_ebitda_FY2027 (by decide) = some (12349500 / 140141 : ℚ) := by
  norm_num [evaluateGrowthTyped, evaluateRatio, growthPercent, ratioPercent, DBS26_ebitda_FY2026, DBS26_ebitda_FY2027, DBS26_ebitda_FY2026_context, DBS26_ebitda_FY2027_context]
theorem DBS26_calc_ebitda_growth_2027 : ¬ Within (growthPercent (140141 / 1 : ℚ) (263636 / 1 : ℚ)) (438 / 5 : ℚ) (1 / 20 : ℚ) := by
  norm_num [Within, growthPercent, ratioPercent, abs_of_nonneg, abs_of_nonpos]

-- DBS26:calc:net_profit_growth:2025; assumptions remain in immutable interpretation JSON.
theorem DBS26_calc_net_profit_growth_2025_exec : evaluateGrowthTyped DBS26_net_profit_FY2024 DBS26_net_profit_FY2025 (by decide) = some (524425 / 4039 : ℚ) := by
  norm_num [evaluateGrowthTyped, evaluateRatio, growthPercent, ratioPercent, DBS26_net_profit_FY2024, DBS26_net_profit_FY2025, DBS26_net_profit_FY2024_context, DBS26_net_profit_FY2025_context]
theorem DBS26_calc_net_profit_growth_2025 : Within (growthPercent (32312 / 1 : ℚ) (74266 / 1 : ℚ)) (649 / 5 : ℚ) (1 / 20 : ℚ) := by
  norm_num [Within, growthPercent, ratioPercent, abs_of_nonneg, abs_of_nonpos]

-- DBS26:calc:net_profit_growth:2026; assumptions remain in immutable interpretation JSON.
theorem DBS26_calc_net_profit_growth_2026_exec : evaluateGrowthTyped DBS26_net_profit_FY2025 DBS26_net_profit_FY2026 (by decide) = some (2136500 / 37133 : ℚ) := by
  norm_num [evaluateGrowthTyped, evaluateRatio, growthPercent, ratioPercent, DBS26_net_profit_FY2025, DBS26_net_profit_FY2026, DBS26_net_profit_FY2025_context, DBS26_net_profit_FY2026_context]
theorem DBS26_calc_net_profit_growth_2026 : Within (growthPercent (74266 / 1 : ℚ) (116996 / 1 : ℚ)) (115 / 2 : ℚ) (1 / 20 : ℚ) := by
  norm_num [Within, growthPercent, ratioPercent, abs_of_nonneg, abs_of_nonpos]

-- DBS26:calc:net_profit_growth:2027; assumptions remain in immutable interpretation JSON.
theorem DBS26_calc_net_profit_growth_2027_exec : evaluateGrowthTyped DBS26_net_profit_FY2026 DBS26_net_profit_FY2027 (by decide) = some (2504350 / 29249 : ℚ) := by
  norm_num [evaluateGrowthTyped, evaluateRatio, growthPercent, ratioPercent, DBS26_net_profit_FY2026, DBS26_net_profit_FY2027, DBS26_net_profit_FY2026_context, DBS26_net_profit_FY2027_context]
theorem DBS26_calc_net_profit_growth_2027 : ¬ Within (growthPercent (116996 / 1 : ℚ) (217170 / 1 : ℚ)) (85 / 1 : ℚ) (1 / 20 : ℚ) := by
  norm_num [Within, growthPercent, ratioPercent, abs_of_nonneg, abs_of_nonpos]

-- DBS26:calc:free_cash_flow_growth:2025; assumptions remain in immutable interpretation JSON.
theorem DBS26_calc_free_cash_flow_growth_2025_exec : evaluateGrowthTyped DBS26_free_cash_flow_FY2024 DBS26_free_cash_flow_FY2025 (by decide) = some (3383200 / 27021 : ℚ) := by
  norm_num [evaluateGrowthTyped, evaluateRatio, growthPercent, ratioPercent, DBS26_free_cash_flow_FY2024, DBS26_free_cash_flow_FY2025, DBS26_free_cash_flow_FY2024_context, DBS26_free_cash_flow_FY2025_context]
theorem DBS26_calc_free_cash_flow_growth_2025 : Within (growthPercent (27021 / 1 : ℚ) (60853 / 1 : ℚ)) (626 / 5 : ℚ) (1 / 20 : ℚ) := by
  norm_num [Within, growthPercent, ratioPercent, abs_of_nonneg, abs_of_nonpos]

-- DBS26:calc:free_cash_flow_growth:2026; assumptions remain in immutable interpretation JSON.
theorem DBS26_calc_free_cash_flow_growth_2026_exec : evaluateGrowthTyped DBS26_free_cash_flow_FY2025 DBS26_free_cash_flow_FY2026 (by decide) = some (3582400 / 60853 : ℚ) := by
  norm_num [evaluateGrowthTyped, evaluateRatio, growthPercent, ratioPercent, DBS26_free_cash_flow_FY2025, DBS26_free_cash_flow_FY2026, DBS26_free_cash_flow_FY2025_context, DBS26_free_cash_flow_FY2026_context]
theorem DBS26_calc_free_cash_flow_growth_2026 : Within (growthPercent (60853 / 1 : ℚ) (96677 / 1 : ℚ)) (589 / 10 : ℚ) (1 / 20 : ℚ) := by
  norm_num [Within, growthPercent, ratioPercent, abs_of_nonneg, abs_of_nonpos]

-- DBS26:calc:free_cash_flow_growth:2027; assumptions remain in immutable interpretation JSON.
theorem DBS26_calc_free_cash_flow_growth_2027_exec : evaluateGrowthTyped DBS26_free_cash_flow_FY2026 DBS26_free_cash_flow_FY2027 (by decide) = some (10103600 / 96677 : ℚ) := by
  norm_num [evaluateGrowthTyped, evaluateRatio, growthPercent, ratioPercent, DBS26_free_cash_flow_FY2026, DBS26_free_cash_flow_FY2027, DBS26_free_cash_flow_FY2026_context, DBS26_free_cash_flow_FY2027_context]
theorem DBS26_calc_free_cash_flow_growth_2027 : ¬ Within (growthPercent (96677 / 1 : ℚ) (197713 / 1 : ℚ)) (522 / 5 : ℚ) (1 / 20 : ℚ) := by
  norm_num [Within, growthPercent, ratioPercent, abs_of_nonneg, abs_of_nonpos]

-- DBS26:calc:capital_expenditure_growth:2025; assumptions remain in immutable interpretation JSON.
theorem DBS26_calc_capital_expenditure_growth_2025_exec : evaluateGrowthTyped DBS26_capital_expenditure_FY2024 DBS26_capital_expenditure_FY2025 (by decide) = some (54200 / 267 : ℚ) := by
  norm_num [evaluateGrowthTyped, evaluateRatio, growthPercent, ratioPercent, DBS26_capital_expenditure_FY2024, DBS26_capital_expenditure_FY2025, DBS26_capital_expenditure_FY2024_context, DBS26_capital_expenditure_FY2025_context]
theorem DBS26_calc_capital_expenditure_growth_2025 : Within (growthPercent (1068 / 1 : ℚ) (3236 / 1 : ℚ)) (203 / 1 : ℚ) (1 / 20 : ℚ) := by
  norm_num [Within, growthPercent, ratioPercent, abs_of_nonneg, abs_of_nonpos]

-- DBS26:calc:capital_expenditure_growth:2026; assumptions remain in immutable interpretation JSON.
theorem DBS26_calc_capital_expenditure_growth_2026_exec : evaluateGrowthTyped DBS26_capital_expenditure_FY2025 DBS26_capital_expenditure_FY2026 (by decide) = some (70150 / 809 : ℚ) := by
  norm_num [evaluateGrowthTyped, evaluateRatio, growthPercent, ratioPercent, DBS26_capital_expenditure_FY2025, DBS26_capital_expenditure_FY2026, DBS26_capital_expenditure_FY2025_context, DBS26_capital_expenditure_FY2026_context]
theorem DBS26_calc_capital_expenditure_growth_2026 : Within (growthPercent (3236 / 1 : ℚ) (6042 / 1 : ℚ)) (867 / 10 : ℚ) (1 / 20 : ℚ) := by
  norm_num [Within, growthPercent, ratioPercent, abs_of_nonneg, abs_of_nonpos]

-- DBS26:calc:capital_expenditure_growth:2027; assumptions remain in immutable interpretation JSON.
theorem DBS26_calc_capital_expenditure_growth_2027_exec : evaluateGrowthTyped DBS26_capital_expenditure_FY2026 DBS26_capital_expenditure_FY2027 (by decide) = some (39150 / 1007 : ℚ) := by
  norm_num [evaluateGrowthTyped, evaluateRatio, growthPercent, ratioPercent, DBS26_capital_expenditure_FY2026, DBS26_capital_expenditure_FY2027, DBS26_capital_expenditure_FY2026_context, DBS26_capital_expenditure_FY2027_context]
theorem DBS26_calc_capital_expenditure_growth_2027 : ¬ Within (growthPercent (6042 / 1 : ℚ) (8391 / 1 : ℚ)) (191 / 5 : ℚ) (1 / 20 : ℚ) := by
  norm_num [Within, growthPercent, ratioPercent, abs_of_nonneg, abs_of_nonpos]

-- DBS26:calc:ebitda_margin:2024; assumptions remain in immutable interpretation JSON.
theorem DBS26_calc_ebitda_margin_2024_exec : evaluateShareTyped DBS26_revenue_FY2024 DBS26_ebitda_FY2024 (by decide) = some (1932100 / 30461 : ℚ) := by
  norm_num [evaluateShareTyped, evaluateRatio, growthPercent, ratioPercent, DBS26_revenue_FY2024, DBS26_ebitda_FY2024, DBS26_revenue_FY2024_context, DBS26_ebitda_FY2024_context]
theorem DBS26_calc_ebitda_margin_2024 : Within (ratioPercent (60922 / 1 : ℚ) (38642 / 1 : ℚ)) (317 / 5 : ℚ) (1 / 20 : ℚ) := by
  norm_num [Within, growthPercent, ratioPercent, abs_of_nonneg, abs_of_nonpos]

-- DBS26:calc:ebitda_margin:2025; assumptions remain in immutable interpretation JSON.
theorem DBS26_calc_ebitda_margin_2025_exec : evaluateShareTyped DBS26_revenue_FY2025 DBS26_ebitda_FY2025 (by decide) = some (8865200 / 130497 : ℚ) := by
  norm_num [evaluateShareTyped, evaluateRatio, growthPercent, ratioPercent, DBS26_revenue_FY2025, DBS26_ebitda_FY2025, DBS26_revenue_FY2025_context, DBS26_ebitda_FY2025_context]
theorem DBS26_calc_ebitda_margin_2025 : Within (ratioPercent (130497 / 1 : ℚ) (88652 / 1 : ℚ)) (679 / 10 : ℚ) (1 / 20 : ℚ) := by
  norm_num [Within, growthPercent, ratioPercent, abs_of_nonneg, abs_of_nonpos]

-- DBS26:calc:ebitda_margin:2026; assumptions remain in immutable interpretation JSON.
theorem DBS26_calc_ebitda_margin_2026_exec : evaluateShareTyped DBS26_revenue_FY2026 DBS26_ebitda_FY2026 (by decide) = some (7007050 / 107969 : ℚ) := by
  norm_num [evaluateShareTyped, evaluateRatio, growthPercent, ratioPercent, DBS26_revenue_FY2026, DBS26_ebitda_FY2026, DBS26_revenue_FY2026_context, DBS26_ebitda_FY2026_context]
theorem DBS26_calc_ebitda_margin_2026 : Within (ratioPercent (215938 / 1 : ℚ) (140141 / 1 : ℚ)) (649 / 10 : ℚ) (1 / 20 : ℚ) := by
  norm_num [Within, growthPercent, ratioPercent, abs_of_nonneg, abs_of_nonpos]

-- DBS26:calc:ebitda_margin:2027; assumptions remain in immutable interpretation JSON.
theorem DBS26_calc_ebitda_margin_2027_exec : evaluateShareTyped DBS26_revenue_FY2027 DBS26_ebitda_FY2027 (by decide) = some (1647725 / 24509 : ℚ) := by
  norm_num [evaluateShareTyped, evaluateRatio, growthPercent, ratioPercent, DBS26_revenue_FY2027, DBS26_ebitda_FY2027, DBS26_revenue_FY2027_context, DBS26_ebitda_FY2027_context]
theorem DBS26_calc_ebitda_margin_2027 : ¬ Within (ratioPercent (392144 / 1 : ℚ) (263636 / 1 : ℚ)) (67 / 1 : ℚ) (1 / 20 : ℚ) := by
  norm_num [Within, growthPercent, ratioPercent, abs_of_nonneg, abs_of_nonpos]

-- DBS26:calc:net_margin:2024; assumptions remain in immutable interpretation JSON.
theorem DBS26_calc_net_margin_2024_exec : evaluateShareTyped DBS26_revenue_FY2024 DBS26_net_profit_FY2024 (by decide) = some (1615600 / 30461 : ℚ) := by
  norm_num [evaluateShareTyped, evaluateRatio, growthPercent, ratioPercent, DBS26_revenue_FY2024, DBS26_net_profit_FY2024, DBS26_revenue_FY2024_context, DBS26_net_profit_FY2024_context]
theorem DBS26_calc_net_margin_2024 : Within (ratioPercent (60922 / 1 : ℚ) (32312 / 1 : ℚ)) (53 / 1 : ℚ) (1 / 20 : ℚ) := by
  norm_num [Within, growthPercent, ratioPercent, abs_of_nonneg, abs_of_nonpos]

-- DBS26:calc:net_margin:2025; assumptions remain in immutable interpretation JSON.
theorem DBS26_calc_net_margin_2025_exec : evaluateShareTyped DBS26_revenue_FY2025 DBS26_net_profit_FY2025 (by decide) = some (7426600 / 130497 : ℚ) := by
  norm_num [evaluateShareTyped, evaluateRatio, growthPercent, ratioPercent, DBS26_revenue_FY2025, DBS26_net_profit_FY2025, DBS26_revenue_FY2025_context, DBS26_net_profit_FY2025_context]
theorem DBS26_calc_net_margin_2025 : Within (ratioPercent (130497 / 1 : ℚ) (74266 / 1 : ℚ)) (569 / 10 : ℚ) (1 / 20 : ℚ) := by
  norm_num [Within, growthPercent, ratioPercent, abs_of_nonneg, abs_of_nonpos]

-- DBS26:calc:net_margin:2026; assumptions remain in immutable interpretation JSON.
theorem DBS26_calc_net_margin_2026_exec : evaluateShareTyped DBS26_revenue_FY2026 DBS26_net_profit_FY2026 (by decide) = some (5849800 / 107969 : ℚ) := by
  norm_num [evaluateShareTyped, evaluateRatio, growthPercent, ratioPercent, DBS26_revenue_FY2026, DBS26_net_profit_FY2026, DBS26_revenue_FY2026_context, DBS26_net_profit_FY2026_context]
theorem DBS26_calc_net_margin_2026 : Within (ratioPercent (215938 / 1 : ℚ) (116996 / 1 : ℚ)) (271 / 5 : ℚ) (1 / 20 : ℚ) := by
  norm_num [Within, growthPercent, ratioPercent, abs_of_nonneg, abs_of_nonpos]

-- DBS26:calc:net_margin:2027; assumptions remain in immutable interpretation JSON.
theorem DBS26_calc_net_margin_2027_exec : evaluateShareTyped DBS26_revenue_FY2027 DBS26_net_profit_FY2027 (by decide) = some (2714625 / 49018 : ℚ) := by
  norm_num [evaluateShareTyped, evaluateRatio, growthPercent, ratioPercent, DBS26_revenue_FY2027, DBS26_net_profit_FY2027, DBS26_revenue_FY2027_context, DBS26_net_profit_FY2027_context]
theorem DBS26_calc_net_margin_2027 : ¬ Within (ratioPercent (392144 / 1 : ℚ) (217170 / 1 : ℚ)) (553 / 10 : ℚ) (1 / 20 : ℚ) := by
  norm_num [Within, growthPercent, ratioPercent, abs_of_nonneg, abs_of_nonpos]

end ReportModels.DBS26
