module
public import ResearchCore.Revisions
@[expose] public section
set_option autoImplicit false
namespace ReportModels.PhillipRevisions
open ResearchCore.Finance ResearchCore.Revisions
-- psr-51bd260a8b2e:model:0; reading SHA256 bf965d9375d94b57f0a2b4dd7d072ef89697dd8c5c4d8b0ec886bcc34397a899
-- Assumptions and quote bindings are retained in the immutable reading JSON.
def Ccd8ee48258850f_revenue_context : Context := ⟨"NVIDIA", "revenue", "source-definition alignment assumed", "FY24e", .usd, .one⟩
def Ccd8ee48258850f_profit_context : Context := ⟨"NVIDIA", "PATMI", "source-definition alignment assumed", "FY24e", .usd, .one⟩
def Ccd8ee48258850f_revenue : Revision Ccd8ee48258850f_revenue_context .forecast := ⟨(30 / 1 : ℚ), "psr-51bd260a8b2e:model:0:revenue_pct"⟩
def Ccd8ee48258850f_profit : Revision Ccd8ee48258850f_profit_context .forecast := ⟨(52 / 1 : ℚ), "psr-51bd260a8b2e:model:0:profit_pct"⟩
theorem Ccd8ee48258850f_typed_factor : marginFactorTyped Ccd8ee48258850f_revenue Ccd8ee48258850f_profit (by decide) = some (76 / 65 : ℚ) := by
  norm_num [marginFactorTyped, Ccd8ee48258850f_revenue, Ccd8ee48258850f_profit, Ccd8ee48258850f_revenue_context, Ccd8ee48258850f_profit_context, multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem Ccd8ee48258850f_change : factorChangePercent (relativeFactor (30 / 1 : ℚ) (52 / 1 : ℚ)) = (220 / 13 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem Ccd8ee48258850f_direction (oldMargin : ℚ) (hm : 0 < oldMargin) : oldMargin < oldMargin * relativeFactor (30 / 1 : ℚ) (52 / 1 : ℚ) := by
  exact positive_margin_increases oldMargin (relativeFactor (30 / 1 : ℚ) (52 / 1 : ℚ)) hm (by norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos])
-- psr-51bd260a8b2e:model:1; reading SHA256 bf965d9375d94b57f0a2b4dd7d072ef89697dd8c5c4d8b0ec886bcc34397a899
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem C6492b9be4393a9_difference : (440 / 1 : ℚ) - (315 / 1 : ℚ) = (125 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C6492b9be4393a9_relative : targetChangePercent (315 / 1 : ℚ) (440 / 1 : ℚ) = some (2500 / 63 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-ef67454c35cd:model:0; reading SHA256 fbbc1b6e57b5c222249db723e865bd9b7c1f18c18ea4278b66138243736b2186
-- Assumptions and quote bindings are retained in the immutable reading JSON.
def C3d58cc2f0feb84_revenue_context : Context := ⟨"NVIDIA", "revenue", "source-definition alignment assumed", "FY24e", .usd, .one⟩
def C3d58cc2f0feb84_profit_context : Context := ⟨"NVIDIA", "PATMI", "source-definition alignment assumed", "FY24e", .usd, .one⟩
def C3d58cc2f0feb84_revenue : Revision C3d58cc2f0feb84_revenue_context .forecast := ⟨(35 / 1 : ℚ), "psr-ef67454c35cd:model:0:revenue_pct"⟩
def C3d58cc2f0feb84_profit : Revision C3d58cc2f0feb84_profit_context .forecast := ⟨(69 / 1 : ℚ), "psr-ef67454c35cd:model:0:profit_pct"⟩
theorem C3d58cc2f0feb84_typed_factor : marginFactorTyped C3d58cc2f0feb84_revenue C3d58cc2f0feb84_profit (by decide) = some (169 / 135 : ℚ) := by
  norm_num [marginFactorTyped, C3d58cc2f0feb84_revenue, C3d58cc2f0feb84_profit, C3d58cc2f0feb84_revenue_context, C3d58cc2f0feb84_profit_context, multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C3d58cc2f0feb84_change : factorChangePercent (relativeFactor (35 / 1 : ℚ) (69 / 1 : ℚ)) = (680 / 27 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C3d58cc2f0feb84_direction (oldMargin : ℚ) (hm : 0 < oldMargin) : oldMargin < oldMargin * relativeFactor (35 / 1 : ℚ) (69 / 1 : ℚ) := by
  exact positive_margin_increases oldMargin (relativeFactor (35 / 1 : ℚ) (69 / 1 : ℚ)) hm (by norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos])
-- psr-ef67454c35cd:model:1; reading SHA256 fbbc1b6e57b5c222249db723e865bd9b7c1f18c18ea4278b66138243736b2186
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem Caa549423d0edd1_difference : (645 / 1 : ℚ) - (440 / 1 : ℚ) = (205 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem Caa549423d0edd1_relative : targetChangePercent (440 / 1 : ℚ) (645 / 1 : ℚ) = some (1025 / 22 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-a62f0a57fc24:model:0; reading SHA256 14d54c7910a545f43451d7b310971e4e7724e42cac2049ab71cb44bda97ed016
-- Assumptions and quote bindings are retained in the immutable reading JSON.
def Cc871cf481dcb4a_revenue_context : Context := ⟨"NVIDIA", "revenue", "source-definition alignment assumed", "FY24e", .usd, .one⟩
def Cc871cf481dcb4a_profit_context : Context := ⟨"NVIDIA", "PATMI", "source-definition alignment assumed", "FY24e", .usd, .one⟩
def Cc871cf481dcb4a_revenue : Revision Cc871cf481dcb4a_revenue_context .forecast := ⟨(13 / 1 : ℚ), "psr-a62f0a57fc24:model:0:revenue_pct"⟩
def Cc871cf481dcb4a_profit : Revision Cc871cf481dcb4a_profit_context .forecast := ⟨(27 / 1 : ℚ), "psr-a62f0a57fc24:model:0:profit_pct"⟩
theorem Cc871cf481dcb4a_typed_factor : marginFactorTyped Cc871cf481dcb4a_revenue Cc871cf481dcb4a_profit (by decide) = some (127 / 113 : ℚ) := by
  norm_num [marginFactorTyped, Cc871cf481dcb4a_revenue, Cc871cf481dcb4a_profit, Cc871cf481dcb4a_revenue_context, Cc871cf481dcb4a_profit_context, multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem Cc871cf481dcb4a_change : factorChangePercent (relativeFactor (13 / 1 : ℚ) (27 / 1 : ℚ)) = (1400 / 113 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem Cc871cf481dcb4a_direction (oldMargin : ℚ) (hm : 0 < oldMargin) : oldMargin < oldMargin * relativeFactor (13 / 1 : ℚ) (27 / 1 : ℚ) := by
  exact positive_margin_increases oldMargin (relativeFactor (13 / 1 : ℚ) (27 / 1 : ℚ)) hm (by norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos])
-- psr-a62f0a57fc24:model:1; reading SHA256 14d54c7910a545f43451d7b310971e4e7724e42cac2049ab71cb44bda97ed016
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem C198cc0532392c0_difference : (685 / 1 : ℚ) - (645 / 1 : ℚ) = (40 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C198cc0532392c0_relative : targetChangePercent (645 / 1 : ℚ) (685 / 1 : ℚ) = some (800 / 129 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-833ec09ca83b:model:0; reading SHA256 b490e2e5ac1e8b57952d6720a01bddfe3f0b123bb804a36b7f119b99c471f5cc
-- Assumptions and quote bindings are retained in the immutable reading JSON.
def C60187f06d5f403_revenue_context : Context := ⟨"NVIDIA", "revenue", "source-definition alignment assumed", "FY25e", .usd, .one⟩
def C60187f06d5f403_profit_context : Context := ⟨"NVIDIA", "PATMI", "source-definition alignment assumed", "FY25e", .usd, .one⟩
def C60187f06d5f403_revenue : Revision C60187f06d5f403_revenue_context .forecast := ⟨(29 / 1 : ℚ), "psr-833ec09ca83b:model:0:revenue_pct"⟩
def C60187f06d5f403_profit : Revision C60187f06d5f403_profit_context .forecast := ⟨(35 / 1 : ℚ), "psr-833ec09ca83b:model:0:profit_pct"⟩
theorem C60187f06d5f403_typed_factor : marginFactorTyped C60187f06d5f403_revenue C60187f06d5f403_profit (by decide) = some (45 / 43 : ℚ) := by
  norm_num [marginFactorTyped, C60187f06d5f403_revenue, C60187f06d5f403_profit, C60187f06d5f403_revenue_context, C60187f06d5f403_profit_context, multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C60187f06d5f403_change : factorChangePercent (relativeFactor (29 / 1 : ℚ) (35 / 1 : ℚ)) = (200 / 43 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C60187f06d5f403_direction (oldMargin : ℚ) (hm : 0 < oldMargin) : oldMargin < oldMargin * relativeFactor (29 / 1 : ℚ) (35 / 1 : ℚ) := by
  exact positive_margin_increases oldMargin (relativeFactor (29 / 1 : ℚ) (35 / 1 : ℚ)) hm (by norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos])
-- psr-833ec09ca83b:model:1; reading SHA256 b490e2e5ac1e8b57952d6720a01bddfe3f0b123bb804a36b7f119b99c471f5cc
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem Ca76b231508f4e9_difference : (970 / 1 : ℚ) - (685 / 1 : ℚ) = (285 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem Ca76b231508f4e9_relative : targetChangePercent (685 / 1 : ℚ) (970 / 1 : ℚ) = some (5700 / 137 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-9ed0841615d9:model:0; reading SHA256 fb6483ad9140c7d62ffedbd7a144bfe5a76d04da0764b0e88eea626fd76189a5
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem Ca631ece2b0a871_factor : multiplier (14 / 1 : ℚ) = (57 / 50 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-9ed0841615d9:model:1; reading SHA256 fb6483ad9140c7d62ffedbd7a144bfe5a76d04da0764b0e88eea626fd76189a5
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem C5c0c9b5988fff2_factor : multiplier (38 / 1 : ℚ) = (69 / 50 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-9ed0841615d9:model:2; reading SHA256 fb6483ad9140c7d62ffedbd7a144bfe5a76d04da0764b0e88eea626fd76189a5
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem C1c996a147f40af_difference : (1400 / 1 : ℚ) - (970 / 1 : ℚ) = (430 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C1c996a147f40af_relative : targetChangePercent (970 / 1 : ℚ) (1400 / 1 : ℚ) = some (4300 / 97 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-42f13d8c52a6:model:0; reading SHA256 b1bab36715b53d74c3e5d05e86d4406439c03c2df98fc93ea79f96554d2aeed9
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem C9d60fda0a06680_factor : multiplier (9 / 1 : ℚ) = (109 / 100 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-42f13d8c52a6:model:1; reading SHA256 b1bab36715b53d74c3e5d05e86d4406439c03c2df98fc93ea79f96554d2aeed9
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem Ce3f94fa37dfc2f_factor : multiplier (9 / 1 : ℚ) = (109 / 100 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-42f13d8c52a6:model:2; reading SHA256 b1bab36715b53d74c3e5d05e86d4406439c03c2df98fc93ea79f96554d2aeed9
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem Cce56fd4dc359a8_difference : (155 / 1 : ℚ) - (140 / 1 : ℚ) = (15 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem Cce56fd4dc359a8_relative : targetChangePercent (140 / 1 : ℚ) (155 / 1 : ℚ) = some (75 / 7 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-0ce9c438973e:model:0; reading SHA256 4348012592a406b82148f2db21ffcac01f5107b9d6435bcb23328b05f0ed38f4
-- Assumptions and quote bindings are retained in the immutable reading JSON.
def C73c7f90ece39e8_revenue_context : Context := ⟨"NVIDIA", "revenue", "source-definition alignment assumed", "FY26e", .usd, .one⟩
def C73c7f90ece39e8_profit_context : Context := ⟨"NVIDIA", "PATMI", "source-definition alignment assumed", "FY26e", .usd, .one⟩
def C73c7f90ece39e8_revenue : Revision C73c7f90ece39e8_revenue_context .forecast := ⟨(5 / 1 : ℚ), "psr-0ce9c438973e:model:0:revenue_pct"⟩
def C73c7f90ece39e8_profit : Revision C73c7f90ece39e8_profit_context .forecast := ⟨(7 / 1 : ℚ), "psr-0ce9c438973e:model:0:profit_pct"⟩
theorem C73c7f90ece39e8_typed_factor : marginFactorTyped C73c7f90ece39e8_revenue C73c7f90ece39e8_profit (by decide) = some (107 / 105 : ℚ) := by
  norm_num [marginFactorTyped, C73c7f90ece39e8_revenue, C73c7f90ece39e8_profit, C73c7f90ece39e8_revenue_context, C73c7f90ece39e8_profit_context, multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C73c7f90ece39e8_change : factorChangePercent (relativeFactor (5 / 1 : ℚ) (7 / 1 : ℚ)) = (40 / 21 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C73c7f90ece39e8_direction (oldMargin : ℚ) (hm : 0 < oldMargin) : oldMargin < oldMargin * relativeFactor (5 / 1 : ℚ) (7 / 1 : ℚ) := by
  exact positive_margin_increases oldMargin (relativeFactor (5 / 1 : ℚ) (7 / 1 : ℚ)) hm (by norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos])
-- psr-0ce9c438973e:model:1; reading SHA256 4348012592a406b82148f2db21ffcac01f5107b9d6435bcb23328b05f0ed38f4
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem Cc80aa75ddfd20b_difference : (160 / 1 : ℚ) - (155 / 1 : ℚ) = (5 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem Cc80aa75ddfd20b_relative : targetChangePercent (155 / 1 : ℚ) (160 / 1 : ℚ) = some (100 / 31 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-6bca51b9ae4c:model:0; reading SHA256 735d1e89d2ad8b541a30de50c513de803ec58568c28af0a50f4b6545e756b1e0
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem Cbba5415379ae20_unchanged : (160 / 1 : ℚ) - (160 / 1 : ℚ) = 0 := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-a6414dbbc2d6:model:0; reading SHA256 416ad87f4f75189e56b5ccda70740bb94c454d58ca36c5f630f7a317ef791c7c
-- Assumptions and quote bindings are retained in the immutable reading JSON.
def Cef039c758b194c_revenue_context : Context := ⟨"NVIDIA", "revenue", "source-definition alignment assumed", "FY26e", .usd, .one⟩
def Cef039c758b194c_profit_context : Context := ⟨"NVIDIA", "PATMI", "source-definition alignment assumed", "FY26e", .usd, .one⟩
def Cef039c758b194c_revenue : Revision Cef039c758b194c_revenue_context .forecast := ⟨(5 / 1 : ℚ), "psr-a6414dbbc2d6:model:0:revenue_pct"⟩
def Cef039c758b194c_profit : Revision Cef039c758b194c_profit_context .forecast := ⟨(-3 / 1 : ℚ), "psr-a6414dbbc2d6:model:0:profit_pct"⟩
theorem Cef039c758b194c_typed_factor : marginFactorTyped Cef039c758b194c_revenue Cef039c758b194c_profit (by decide) = some (97 / 105 : ℚ) := by
  norm_num [marginFactorTyped, Cef039c758b194c_revenue, Cef039c758b194c_profit, Cef039c758b194c_revenue_context, Cef039c758b194c_profit_context, multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem Cef039c758b194c_change : factorChangePercent (relativeFactor (5 / 1 : ℚ) (-3 / 1 : ℚ)) = (-160 / 21 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem Cef039c758b194c_direction (oldMargin : ℚ) (hm : 0 < oldMargin) : oldMargin * relativeFactor (5 / 1 : ℚ) (-3 / 1 : ℚ) < oldMargin := by
  exact positive_margin_decreases oldMargin (relativeFactor (5 / 1 : ℚ) (-3 / 1 : ℚ)) hm (by norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos])
-- psr-a6414dbbc2d6:model:1; reading SHA256 416ad87f4f75189e56b5ccda70740bb94c454d58ca36c5f630f7a317ef791c7c
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem C373f14c8168584_difference : (130 / 1 : ℚ) - (160 / 1 : ℚ) = (-30 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C373f14c8168584_relative : targetChangePercent (160 / 1 : ℚ) (130 / 1 : ℚ) = some (-75 / 4 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-a6414dbbc2d6:model:2; reading SHA256 416ad87f4f75189e56b5ccda70740bb94c454d58ca36c5f630f7a317ef791c7c
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem C9c0a1cf1cf0d9f_pp : percentagePointChange (34 / 5 : ℚ) (79 / 10 : ℚ) = (11 / 10 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C9c0a1cf1cf0d9f_bps : basisPointChange (34 / 5 : ℚ) (79 / 10 : ℚ) = (110 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-4efd12b8a7ff:model:0; reading SHA256 7b5d048b711b9bcf09da1b26d84b784bba5c318b3e73717a9cfcda46ac681cbb
-- Assumptions and quote bindings are retained in the immutable reading JSON.
def Ccf61613622d177_revenue_context : Context := ⟨"NVIDIA", "revenue", "source-definition alignment assumed", "FY26e", .usd, .one⟩
def Ccf61613622d177_profit_context : Context := ⟨"NVIDIA", "PATMI", "source-definition alignment assumed", "FY26e", .usd, .one⟩
def Ccf61613622d177_revenue : Revision Ccf61613622d177_revenue_context .forecast := ⟨(0 / 1 : ℚ), "psr-4efd12b8a7ff:model:0:revenue_pct"⟩
def Ccf61613622d177_profit : Revision Ccf61613622d177_profit_context .forecast := ⟨(-3 / 1 : ℚ), "psr-4efd12b8a7ff:model:0:profit_pct"⟩
theorem Ccf61613622d177_typed_factor : marginFactorTyped Ccf61613622d177_revenue Ccf61613622d177_profit (by decide) = some (97 / 100 : ℚ) := by
  norm_num [marginFactorTyped, Ccf61613622d177_revenue, Ccf61613622d177_profit, Ccf61613622d177_revenue_context, Ccf61613622d177_profit_context, multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem Ccf61613622d177_change : factorChangePercent (relativeFactor (0 / 1 : ℚ) (-3 / 1 : ℚ)) = (-3 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem Ccf61613622d177_direction (oldMargin : ℚ) (hm : 0 < oldMargin) : oldMargin * relativeFactor (0 / 1 : ℚ) (-3 / 1 : ℚ) < oldMargin := by
  exact positive_margin_decreases oldMargin (relativeFactor (0 / 1 : ℚ) (-3 / 1 : ℚ)) hm (by norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos])
-- psr-4efd12b8a7ff:model:1; reading SHA256 7b5d048b711b9bcf09da1b26d84b784bba5c318b3e73717a9cfcda46ac681cbb
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem C08dca7de78fe00_difference : (145 / 1 : ℚ) - (130 / 1 : ℚ) = (15 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C08dca7de78fe00_relative : targetChangePercent (130 / 1 : ℚ) (145 / 1 : ℚ) = some (150 / 13 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-4efd12b8a7ff:model:2; reading SHA256 7b5d048b711b9bcf09da1b26d84b784bba5c318b3e73717a9cfcda46ac681cbb
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem C14794bcdd8dcae_pp : percentagePointChange (79 / 10 : ℚ) (15 / 2 : ℚ) = (-2 / 5 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C14794bcdd8dcae_bps : basisPointChange (79 / 10 : ℚ) (15 / 2 : ℚ) = (-40 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-a403d3c6e067:model:0; reading SHA256 7705f5ffa889ff17373a743fce8c7a05acc593856fe2a164f30373ead3d03380
-- Assumptions and quote bindings are retained in the immutable reading JSON.
def C0561fde6b6cef0_revenue_context : Context := ⟨"NVIDIA", "revenue", "source-definition alignment assumed", "FY27e", .usd, .one⟩
def C0561fde6b6cef0_profit_context : Context := ⟨"NVIDIA", "PATMI", "source-definition alignment assumed", "FY27e", .usd, .one⟩
def C0561fde6b6cef0_revenue : Revision C0561fde6b6cef0_revenue_context .forecast := ⟨(24 / 1 : ℚ), "psr-a403d3c6e067:model:0:revenue_pct"⟩
def C0561fde6b6cef0_profit : Revision C0561fde6b6cef0_profit_context .forecast := ⟨(31 / 1 : ℚ), "psr-a403d3c6e067:model:0:profit_pct"⟩
theorem C0561fde6b6cef0_typed_factor : marginFactorTyped C0561fde6b6cef0_revenue C0561fde6b6cef0_profit (by decide) = some (131 / 124 : ℚ) := by
  norm_num [marginFactorTyped, C0561fde6b6cef0_revenue, C0561fde6b6cef0_profit, C0561fde6b6cef0_revenue_context, C0561fde6b6cef0_profit_context, multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C0561fde6b6cef0_change : factorChangePercent (relativeFactor (24 / 1 : ℚ) (31 / 1 : ℚ)) = (175 / 31 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C0561fde6b6cef0_direction (oldMargin : ℚ) (hm : 0 < oldMargin) : oldMargin < oldMargin * relativeFactor (24 / 1 : ℚ) (31 / 1 : ℚ) := by
  exact positive_margin_increases oldMargin (relativeFactor (24 / 1 : ℚ) (31 / 1 : ℚ)) hm (by norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos])
-- psr-a403d3c6e067:model:1; reading SHA256 7705f5ffa889ff17373a743fce8c7a05acc593856fe2a164f30373ead3d03380
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem C81a7e29657ad71_difference : (185 / 1 : ℚ) - (145 / 1 : ℚ) = (40 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C81a7e29657ad71_relative : targetChangePercent (145 / 1 : ℚ) (185 / 1 : ℚ) = some (800 / 29 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-97a098b2da17:model:0; reading SHA256 7bd4c7110309f28fa5040de70d4261c93625e324468c54ca17748f7be7067901
-- Assumptions and quote bindings are retained in the immutable reading JSON.
def Cc01daa952e3831_revenue_context : Context := ⟨"NVIDIA", "revenue", "source-definition alignment assumed", "FY26e", .usd, .one⟩
def Cc01daa952e3831_profit_context : Context := ⟨"NVIDIA", "PATMI", "source-definition alignment assumed", "FY26e", .usd, .one⟩
def Cc01daa952e3831_revenue : Revision Cc01daa952e3831_revenue_context .forecast := ⟨(4 / 1 : ℚ), "psr-97a098b2da17:model:0:revenue_pct"⟩
def Cc01daa952e3831_profit : Revision Cc01daa952e3831_profit_context .forecast := ⟨(10 / 1 : ℚ), "psr-97a098b2da17:model:0:profit_pct"⟩
theorem Cc01daa952e3831_typed_factor : marginFactorTyped Cc01daa952e3831_revenue Cc01daa952e3831_profit (by decide) = some (55 / 52 : ℚ) := by
  norm_num [marginFactorTyped, Cc01daa952e3831_revenue, Cc01daa952e3831_profit, Cc01daa952e3831_revenue_context, Cc01daa952e3831_profit_context, multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem Cc01daa952e3831_change : factorChangePercent (relativeFactor (4 / 1 : ℚ) (10 / 1 : ℚ)) = (75 / 13 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem Cc01daa952e3831_direction (oldMargin : ℚ) (hm : 0 < oldMargin) : oldMargin < oldMargin * relativeFactor (4 / 1 : ℚ) (10 / 1 : ℚ) := by
  exact positive_margin_increases oldMargin (relativeFactor (4 / 1 : ℚ) (10 / 1 : ℚ)) hm (by norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos])
-- psr-97a098b2da17:model:1; reading SHA256 7bd4c7110309f28fa5040de70d4261c93625e324468c54ca17748f7be7067901
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem C345fdcffcf09df_difference : (200 / 1 : ℚ) - (185 / 1 : ℚ) = (15 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C345fdcffcf09df_relative : targetChangePercent (185 / 1 : ℚ) (200 / 1 : ℚ) = some (300 / 37 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-22e09fd66e9b:model:0; reading SHA256 96879b71a48533dbee902454667f8a179ad90461626057d7dda0d3dd1098d2c7
-- Assumptions and quote bindings are retained in the immutable reading JSON.
def Ce11aaf3486bacc_revenue_context : Context := ⟨"NVIDIA", "revenue", "source-definition alignment assumed", "FY27e", .usd, .one⟩
def Ce11aaf3486bacc_profit_context : Context := ⟨"NVIDIA", "PATMI", "source-definition alignment assumed", "FY27e", .usd, .one⟩
def Ce11aaf3486bacc_revenue : Revision Ce11aaf3486bacc_revenue_context .forecast := ⟨(12 / 1 : ℚ), "psr-22e09fd66e9b:model:0:revenue_pct"⟩
def Ce11aaf3486bacc_profit : Revision Ce11aaf3486bacc_profit_context .forecast := ⟨(4 / 1 : ℚ), "psr-22e09fd66e9b:model:0:profit_pct"⟩
theorem Ce11aaf3486bacc_typed_factor : marginFactorTyped Ce11aaf3486bacc_revenue Ce11aaf3486bacc_profit (by decide) = some (13 / 14 : ℚ) := by
  norm_num [marginFactorTyped, Ce11aaf3486bacc_revenue, Ce11aaf3486bacc_profit, Ce11aaf3486bacc_revenue_context, Ce11aaf3486bacc_profit_context, multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem Ce11aaf3486bacc_change : factorChangePercent (relativeFactor (12 / 1 : ℚ) (4 / 1 : ℚ)) = (-50 / 7 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem Ce11aaf3486bacc_direction (oldMargin : ℚ) (hm : 0 < oldMargin) : oldMargin * relativeFactor (12 / 1 : ℚ) (4 / 1 : ℚ) < oldMargin := by
  exact positive_margin_decreases oldMargin (relativeFactor (12 / 1 : ℚ) (4 / 1 : ℚ)) hm (by norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos])
-- psr-22e09fd66e9b:model:1; reading SHA256 96879b71a48533dbee902454667f8a179ad90461626057d7dda0d3dd1098d2c7
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem Cc830276f0036d0_difference : (220 / 1 : ℚ) - (200 / 1 : ℚ) = (20 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem Cc830276f0036d0_relative : targetChangePercent (200 / 1 : ℚ) (220 / 1 : ℚ) = some (10 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-22e09fd66e9b:model:2; reading SHA256 96879b71a48533dbee902454667f8a179ad90461626057d7dda0d3dd1098d2c7
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem C70896408f065c9_pp : percentagePointChange (9 / 2 : ℚ) (21 / 5 : ℚ) = (-3 / 10 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C70896408f065c9_bps : basisPointChange (9 / 2 : ℚ) (21 / 5 : ℚ) = (-30 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-22e09fd66e9b:model:3; reading SHA256 96879b71a48533dbee902454667f8a179ad90461626057d7dda0d3dd1098d2c7
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem C9861816e02c64e_nominal : valuationDiscount (24 / 1 : ℚ) (28 / 1 : ℚ) = some (100 / 7 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C9861816e02c64e_display_check : ¬ Within (100 * (1 - (24 / 1 : ℚ)/(28 / 1 : ℚ))) (13 / 1 : ℚ) (1 / 2 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C9861816e02c64e_rounding_witness : Within (609 / 25 : ℚ) (24 / 1 : ℚ) (1 / 2 : ℚ) ∧ Within (28 / 1 : ℚ) (28 / 1 : ℚ) (1 / 2 : ℚ) ∧ valuationDiscount (609 / 25 : ℚ) (28 / 1 : ℚ) = some (13 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-a678231475c6:model:0; reading SHA256 9dd1fc434a193e126cf2defd46ed706da741c04fa5fe7931b8c94ca01c8ca38e
-- Assumptions and quote bindings are retained in the immutable reading JSON.
def C65664fae8aeba1_revenue_context : Context := ⟨"NVIDIA", "revenue", "source-definition alignment assumed", "FY27e", .usd, .one⟩
def C65664fae8aeba1_profit_context : Context := ⟨"NVIDIA", "PATMI", "source-definition alignment assumed", "FY27e", .usd, .one⟩
def C65664fae8aeba1_revenue : Revision C65664fae8aeba1_revenue_context .forecast := ⟨(11 / 1 : ℚ), "psr-a678231475c6:model:0:revenue_pct"⟩
def C65664fae8aeba1_profit : Revision C65664fae8aeba1_profit_context .forecast := ⟨(17 / 1 : ℚ), "psr-a678231475c6:model:0:profit_pct"⟩
theorem C65664fae8aeba1_typed_factor : marginFactorTyped C65664fae8aeba1_revenue C65664fae8aeba1_profit (by decide) = some (39 / 37 : ℚ) := by
  norm_num [marginFactorTyped, C65664fae8aeba1_revenue, C65664fae8aeba1_profit, C65664fae8aeba1_revenue_context, C65664fae8aeba1_profit_context, multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C65664fae8aeba1_change : factorChangePercent (relativeFactor (11 / 1 : ℚ) (17 / 1 : ℚ)) = (200 / 37 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C65664fae8aeba1_direction (oldMargin : ℚ) (hm : 0 < oldMargin) : oldMargin < oldMargin * relativeFactor (11 / 1 : ℚ) (17 / 1 : ℚ) := by
  exact positive_margin_increases oldMargin (relativeFactor (11 / 1 : ℚ) (17 / 1 : ℚ)) hm (by norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos])
-- psr-a678231475c6:model:1; reading SHA256 9dd1fc434a193e126cf2defd46ed706da741c04fa5fe7931b8c94ca01c8ca38e
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem Cd27eeaa71830c3_difference : (285 / 1 : ℚ) - (220 / 1 : ℚ) = (65 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem Cd27eeaa71830c3_relative : targetChangePercent (220 / 1 : ℚ) (285 / 1 : ℚ) = some (325 / 11 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-a678231475c6:model:2; reading SHA256 9dd1fc434a193e126cf2defd46ed706da741c04fa5fe7931b8c94ca01c8ca38e
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem Cdcd427afb99a74_pp : percentagePointChange (15 / 2 : ℚ) (79 / 10 : ℚ) = (2 / 5 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem Cdcd427afb99a74_bps : basisPointChange (15 / 2 : ℚ) (79 / 10 : ℚ) = (40 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-2738337cf82a:model:0; reading SHA256 2be4175b7672738f40459a6147fd20ac7db080a03812c21af245e0d7753f74b7
-- Assumptions and quote bindings are retained in the immutable reading JSON.
def C31c51ad6944601_revenue_context : Context := ⟨"NVIDIA", "revenue", "source-definition alignment assumed", "FY27e", .usd, .one⟩
def C31c51ad6944601_profit_context : Context := ⟨"NVIDIA", "PATMI", "source-definition alignment assumed", "FY27e", .usd, .one⟩
def C31c51ad6944601_revenue : Revision C31c51ad6944601_revenue_context .forecast := ⟨(11 / 1 : ℚ), "psr-2738337cf82a:model:0:revenue_pct"⟩
def C31c51ad6944601_profit : Revision C31c51ad6944601_profit_context .forecast := ⟨(11 / 1 : ℚ), "psr-2738337cf82a:model:0:profit_pct"⟩
theorem C31c51ad6944601_typed_factor : marginFactorTyped C31c51ad6944601_revenue C31c51ad6944601_profit (by decide) = some (1 / 1 : ℚ) := by
  norm_num [marginFactorTyped, C31c51ad6944601_revenue, C31c51ad6944601_profit, C31c51ad6944601_revenue_context, C31c51ad6944601_profit_context, multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C31c51ad6944601_change : factorChangePercent (relativeFactor (11 / 1 : ℚ) (11 / 1 : ℚ)) = (0 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C31c51ad6944601_direction (oldMargin : ℚ) (hm : 0 < oldMargin) : oldMargin * relativeFactor (11 / 1 : ℚ) (11 / 1 : ℚ) = oldMargin := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-2738337cf82a:model:1; reading SHA256 2be4175b7672738f40459a6147fd20ac7db080a03812c21af245e0d7753f74b7
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem Cd683fed0dbd1b5_difference : (300 / 1 : ℚ) - (285 / 1 : ℚ) = (15 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem Cd683fed0dbd1b5_relative : targetChangePercent (285 / 1 : ℚ) (300 / 1 : ℚ) = some (100 / 19 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-2738337cf82a:model:2; reading SHA256 2be4175b7672738f40459a6147fd20ac7db080a03812c21af245e0d7753f74b7
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem C0075db6a934e3e_pp : percentagePointChange (79 / 10 : ℚ) (42 / 5 : ℚ) = (1 / 2 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C0075db6a934e3e_bps : basisPointChange (79 / 10 : ℚ) (42 / 5 : ℚ) = (50 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-2738337cf82a:model:3; reading SHA256 2be4175b7672738f40459a6147fd20ac7db080a03812c21af245e0d7753f74b7
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem C39fb1bf3a6cdf0_growth_pp : percentagePointChange (43 / 1 : ℚ) (53 / 1 : ℚ) = (10 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C39fb1bf3a6cdf0_fixed_base_factor : checkedRelativeFactor (43 / 1 : ℚ) (53 / 1 : ℚ) = some (153 / 143 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C39fb1bf3a6cdf0_fixed_base_level_change : factorChangePercent (relativeFactor (43 / 1 : ℚ) (53 / 1 : ℚ)) = (1000 / 143 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-2738337cf82a:model:4; reading SHA256 2be4175b7672738f40459a6147fd20ac7db080a03812c21af245e0d7753f74b7
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem Cd8d148725adb9d_nominal : valuationDiscount (24 / 1 : ℚ) (35 / 1 : ℚ) = some (220 / 7 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem Cd8d148725adb9d_display_check : ¬ Within (100 * (1 - (24 / 1 : ℚ)/(35 / 1 : ℚ))) (32 / 1 : ℚ) (1 / 2 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem Cd8d148725adb9d_rounding_witness : Within (119 / 5 : ℚ) (24 / 1 : ℚ) (1 / 2 : ℚ) ∧ Within (35 / 1 : ℚ) (35 / 1 : ℚ) (1 / 2 : ℚ) ∧ valuationDiscount (119 / 5 : ℚ) (35 / 1 : ℚ) = some (32 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-66e204c2ef4c:model:0; reading SHA256 3a235f2f85d8d706966871daf3e08be831d10bbe018ad810ac407b6a49050de3
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem Cac9aab6785ce32_difference : (225 / 1 : ℚ) - (300 / 1 : ℚ) = (-75 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem Cac9aab6785ce32_relative : targetChangePercent (300 / 1 : ℚ) (225 / 1 : ℚ) = some (-25 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-66e204c2ef4c:model:1; reading SHA256 3a235f2f85d8d706966871daf3e08be831d10bbe018ad810ac407b6a49050de3
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem Ce8e29bba143c3d_pp : percentagePointChange (42 / 5 : ℚ) (10 / 1 : ℚ) = (8 / 5 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem Ce8e29bba143c3d_bps : basisPointChange (42 / 5 : ℚ) (10 / 1 : ℚ) = (160 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-66e204c2ef4c:model:2; reading SHA256 3a235f2f85d8d706966871daf3e08be831d10bbe018ad810ac407b6a49050de3
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem C7c5bd3de284fff_growth_pp : percentagePointChange (70 / 1 : ℚ) (75 / 1 : ℚ) = (5 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C7c5bd3de284fff_fixed_base_factor : checkedRelativeFactor (70 / 1 : ℚ) (75 / 1 : ℚ) = some (35 / 34 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C7c5bd3de284fff_fixed_base_level_change : factorChangePercent (relativeFactor (70 / 1 : ℚ) (75 / 1 : ℚ)) = (50 / 17 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-66e204c2ef4c:model:3; reading SHA256 3a235f2f85d8d706966871daf3e08be831d10bbe018ad810ac407b6a49050de3
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem C6015e250c9897b_growth_pp : percentagePointChange (53 / 1 : ℚ) (65 / 1 : ℚ) = (12 / 1 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C6015e250c9897b_fixed_base_factor : checkedRelativeFactor (53 / 1 : ℚ) (65 / 1 : ℚ) = some (55 / 51 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem C6015e250c9897b_fixed_base_level_change : factorChangePercent (relativeFactor (53 / 1 : ℚ) (65 / 1 : ℚ)) = (400 / 51 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
-- psr-66e204c2ef4c:model:4; reading SHA256 3a235f2f85d8d706966871daf3e08be831d10bbe018ad810ac407b6a49050de3
-- Assumptions and quote bindings are retained in the immutable reading JSON.
theorem Ca7c4916062a713_nominal : valuationDiscount (68 / 5 : ℚ) (18 / 1 : ℚ) = some (220 / 9 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
theorem Ca7c4916062a713_display_check : Within (100 * (1 - (68 / 5 : ℚ)/(18 / 1 : ℚ))) (24 / 1 : ℚ) (1 / 2 : ℚ) := by
  norm_num [multiplier, relativeFactor, factorChangePercent, checkedRelativeFactor, targetChangePercent, growthPercent, percentagePointChange, basisPointChange, valuationDiscount, Within, abs_of_nonneg, abs_of_nonpos]
end ReportModels.PhillipRevisions
