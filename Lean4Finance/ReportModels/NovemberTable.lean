module
public import ResearchCore.GlobalThesis
public import ReportModels.SourceAudit.November

@[expose] public section
set_option autoImplicit false
set_option maxHeartbeats 1500000
namespace ReportModels.NovemberTable
open ResearchCore.GlobalThesis ResearchCore.SourceAudit

inductive Role where
  | fact
  | plan
  | support
  | risk
  | link
  | gap
  | goal
  | history
  | notice

/-- Attribution and evidence adjacency, without asserting future events. -/
def readings : List (String × Role × List Nat × List String) := [
  ("issuer", .fact, [0, 1, 5, 6, 8, 13, 14, 17, 18, 20], []),
  ("date", .gap, [2, 57], []),
  ("headline", .plan, [3], []),
  ("segments", .fact, [4, 7, 9, 10, 12, 15, 16, 19], []),
  ("quote", .fact, [11, 21, 22, 57, 59], ["date"]),
  ("publishedBuy", .goal, [24, 25, 64], ["publishedTP", "buyRule"]),
  ("publishedTP", .goal, [27, 28, 29, 64], ["peg"]),
  ("capital", .fact, [32, 33, 35, 36, 38, 39], []),
  ("yield", .gap, [42, 43], []),
  ("snapshot", .fact, [45, 46, 51, 52, 54, 55], []),
  ("forward", .gap, [47, 48, 59], []),
  ("demand", .support, [23, 26, 30, 31], ["segments"]),
  ("ramp", .support, [31, 34, 37], []),
  ("roadmap", .plan, [37, 40], []),
  ("cpu", .plan, [40, 41, 44], []),
  ("guidance", .plan, [49, 50, 53, 56], []),
  ("supply", .support, [49, 56, 58], ["roadmap", "ramp"]),
  ("backlog", .support, [58, 60], ["demand"]),
  ("conversion", .link, [60, 61], ["backlog"]),
  ("growth", .support, [65], ["ramp", "supply", "demand", "conversion", "cpu"]),
  ("margin", .plan, [65, 66, 67], []),
  ("premium", .risk, [67, 68, 69], []),
  ("risks", .risk, [70, 71, 72, 74], []),
  ("peg", .link, [64], ["growth", "margin", "premium", "risks"]),
  ("chart", .history, [62, 63, 73], []),
  ("finance", .fact, [78, 79, 80, 81, 82, 83, 84, 85, 188], []),
  ("multiples", .fact, [189, 190, 191, 192, 193, 194, 195, 226], []),
  ("credit", .fact, [227, 228, 229, 230, 231, 232, 233, 300], []),
  ("history", .history, [304, 305, 306, 307, 308, 309, 310, 311, 312, 313, 314, 315, 316, 317, 318, 319, 320], []),
  ("buyRule", .link, [321, 322, 324, 328], ["quote", "yield"]),
  ("others", .gap, [323, 325, 326, 327, 328], []),
  ("disclosure", .notice, [329, 330, 331, 332, 333, 334, 335, 336, 337, 338, 339, 340, 341, 342, 343, 344, 345, 346], []),
  ("uncertain", .notice, [347, 348, 349, 350, 351, 352, 353, 354, 355, 356, 357, 361, 362, 363, 364, 365, 366, 367, 368, 369], []),
  ("interest", .notice, [370, 371, 372, 373, 374, 375, 376, 377, 378, 379, 380, 381, 382, 383, 384, 385, 386, 387, 388, 389, 390, 391, 392, 393, 394, 395, 396, 397, 398, 399, 400, 401, 402, 403, 404], []),
  ("distribution", .notice, [408, 409, 410, 411, 412, 413, 414, 415, 416, 417, 418, 419, 420, 421, 422, 423, 424, 425, 426, 427, 428, 429, 430, 431, 432, 433, 434, 435, 436, 437, 438, 439, 440, 441, 442, 443, 444, 445, 446, 447, 448, 449, 450, 451, 452, 453, 454, 455, 456, 457, 458, 459, 460, 461, 462, 463, 464, 465, 466, 467, 468, 469, 470, 471, 472, 473, 474, 475, 476, 477, 478, 479, 480, 481, 482, 483, 484, 485, 486, 487, 488, 489, 490, 491, 492, 493, 494, 495, 496, 497, 498, 499, 500, 501, 502, 503, 504, 505, 506, 507, 508, 509, 510, 511, 512], []),
  ("office", .notice, [513, 514, 515, 516, 517, 518, 519, 520, 521, 522, 523, 524, 525, 526, 527, 528, 529, 530, 531, 532, 533, 534, 535, 536, 537, 538, 539, 540, 541, 542, 543, 544, 545, 546, 547, 548, 549, 550, 551, 552, 553, 554, 555, 556, 557], []),
  ("footer", .notice, [75, 76, 77, 301, 302, 303, 358, 359, 360, 405, 406, 407], [])]

/-- Displayed values as reported. nm is not zero. -/
def printed : List (String × List (Option ℚ)) := [
  ("Sales", [some (60922 : ℚ), some (130497 : ℚ), some (215938 : ℚ), some (424153 : ℚ), some (733933 : ℚ)]),
  ("Sales % y/y", [some (1259 / 10 : ℚ), some (571 / 5 : ℚ), some (131 / 2 : ℚ), some (482 / 5 : ℚ), some (73 : ℚ)]),
  ("Gross Profit", [some (44958 : ℚ), some (98505 : ℚ), some (153994 : ℚ), some (313347 : ℚ), some (530365 : ℚ)]),
  ("Gross Profit % y/y", [some (908 / 5 : ℚ), some (1191 / 10 : ℚ), some (563 / 10 : ℚ), some (514 / 5 : ℚ), some (346 / 5 : ℚ)]),
  ("EBITDA", [some (38642 : ℚ), some (88652 : ℚ), some (140142 : ℚ), some (281840 : ℚ), some (478562 : ℚ)]),
  ("EBITDA % y/y", [some (2651 / 10 : ℚ), some (647 / 5 : ℚ), some (509 / 10 : ℚ), some (102 : ℚ), some (349 / 5 : ℚ)]),
  ("Net Profit", [some (32312 : ℚ), some (74266 : ℚ), some (116996 : ℚ), some (233714 : ℚ), some (397591 : ℚ)]),
  ("Net Profit % y/y", [some (1431 / 5 : ℚ), some (649 / 5 : ℚ), some (115 / 2 : ℚ), some (99 : ℚ), some (351 / 5 : ℚ)]),
  ("FCF", [some (27023 : ℚ), some (60855 : ℚ), some (96677 : ℚ), some (181115 : ℚ), some (342345 : ℚ)]),
  ("FCF % y/y", [some (1219 / 2 : ℚ), some (626 / 5 : ℚ), some (589 / 10 : ℚ), some (883 / 10 : ℚ), some (448 / 5 : ℚ)]),
  ("CAPEX", [some (1069 : ℚ), some (3236 : ℚ), some (6042 : ℚ), some (12285 : ℚ), some (15805 : ℚ)]),
  ("CAPEX % y/y", [some (-417 / 10 : ℚ), some (203 : ℚ), some (867 / 10 : ℚ), some (1037 / 10 : ℚ), some (301 / 10 : ℚ)]),
  ("EBITDA Margin (%)", [some (317 / 5 : ℚ), some (679 / 10 : ℚ), some (619 / 10 : ℚ), some (133 / 2 : ℚ), some (329 / 5 : ℚ)]),
  ("Net Margin (%)", [some (53 : ℚ), some (569 / 10 : ℚ), some (271 / 5 : ℚ), some (55 : ℚ), some (543 / 10 : ℚ)]),
  ("ROA (%)", [some (302 / 5 : ℚ), some (419 / 5 : ℚ), some (147 / 2 : ℚ), some (387 / 5 : ℚ), some (791 / 10 : ℚ)]),
  ("ROE (%)", [some (993 / 10 : ℚ), some (607 / 5 : ℚ), some (989 / 10 : ℚ), some (517 / 5 : ℚ), some (1039 / 10 : ℚ)]),
  ("Tax Rate (%)", [some (72 / 5 : ℚ), some (159 / 10 : ℚ), some (161 / 10 : ℚ), some (33 / 2 : ℚ), some (169 / 10 : ℚ)]),
  ("P/E (x)", [some (959 / 10 : ℚ), some (83 / 2 : ℚ), some (269 / 10 : ℚ), some (13 : ℚ), some (15 / 2 : ℚ)]),
  ("P/B (x)", [some (364 / 5 : ℚ), some (393 / 10 : ℚ), some (98 / 5 : ℚ), some (103 / 10 : ℚ), some (29 / 5 : ℚ)]),
  ("Dividend Yield (%)", [some (0 : ℚ), some (0 : ℚ), some (0 : ℚ), some (3 / 5 : ℚ), some (9 / 10 : ℚ)]),
  ("EV/EBITDA (x)", [some (391 / 10 : ℚ), some (164 / 5 : ℚ), some (343 / 10 : ℚ), some (21 / 2 : ℚ), some (31 / 5 : ℚ)]),
  ("FCF Yield (%)", [some (9 / 10 : ℚ), some (2 : ℚ), some (31 / 10 : ℚ), some (6 : ℚ), some (113 / 10 : ℚ)]),
  ("Debt / Equity (%)", [some (126 / 5 : ℚ), some (107 / 10 : ℚ), some (7 : ℚ), some (109 / 10 : ℚ), some (15 / 2 : ℚ)]),
  ("Net Debt / Equity (x)", [some (-2 / 5 : ℚ), some (-2 / 5 : ℚ), some (-3 / 10 : ℚ), some (-3 / 10 : ℚ), some (-1 / 2 : ℚ)]),
  ("Debt / Assets (%)", [some (33 / 2 : ℚ), some (38 / 5 : ℚ), some (53 / 10 : ℚ), some (79 / 10 : ℚ), some (53 / 10 : ℚ)]),
  ("Net Debt / Assets (x)", [some (-1 / 5 : ℚ), some (-3 / 10 : ℚ), some (-3 / 10 : ℚ), some (-1 / 5 : ℚ), some (-2 / 5 : ℚ)]),
  ("EBITDA / Int Exp (%)", [some (752 / 5 : ℚ), some (3589 / 10 : ℚ), some (2572 / 5 : ℚ), some (12297 / 10 : ℚ), some (11077 / 10 : ℚ)]),
  ("ST Debt / Total Debt (x)", [some (1 / 10 : ℚ), some (0 : ℚ), some (1 / 10 : ℚ), some (0 : ℚ), some (1 / 10 : ℚ)]),
  ("Debt / EBITDA (x)", [some (3 / 10 : ℚ), some (1 / 10 : ℚ), some (1 / 10 : ℚ), some (1 / 10 : ℚ), some (1 / 10 : ℚ)]),
  ("[Cash + CFO] / ST Debt (%)", [some (433 / 10 : ℚ), none, some (827 / 5 : ℚ), some (1592 / 5 : ℚ), some (1646 / 5 : ℚ)]),
  ("Receivables Days", [some (599 / 10 : ℚ), some (129 / 2 : ℚ), some (65 : ℚ), some (344 / 5 : ℚ), some (319 / 5 : ℚ)]),
  ("Days Payable", [some (81 / 5 : ℚ), some (88 / 5 : ℚ), some (83 / 5 : ℚ), some (201 / 10 : ℚ), some (92 / 5 : ℚ)]),
  ("Inventory Days", [some (158 / 5 : ℚ), some (141 / 5 : ℚ), some (181 / 5 : ℚ), some (381 / 10 : ℚ), some (171 / 5 : ℚ)])]

theorem all_cells : printed.length = 33 ∧ (printed.all (fun r => r.2.length == 5)) = true := by decide +kernel

def market : Market := ⟨(12553 / 100 : ℚ), (819 / 100 : ℚ), 13, 10, 15⟩
def statedTarget := (200 : ℚ)
def snapshotYield := (3 / 100 : ℚ)
def fyPE27 := (13 : ℚ)
def fyPE28 := (15 / 2 : ℚ)

def amounts : Books := ⟨
  ⟨(60922 : ℚ), (44958 : ℚ), (38642 : ℚ), (32312 : ℚ), (27023 : ℚ), (1069 : ℚ)⟩,
  ⟨(130497 : ℚ), (98505 : ℚ), (88652 : ℚ), (74266 : ℚ), (60855 : ℚ), (3236 : ℚ)⟩,
  ⟨(215938 : ℚ), (153994 : ℚ), (140142 : ℚ), (116996 : ℚ), (96677 : ℚ), (6042 : ℚ)⟩,
  ⟨(424153 : ℚ), (313347 : ℚ), (281840 : ℚ), (233714 : ℚ), (181115 : ℚ), (12285 : ℚ)⟩,
  ⟨(733933 : ℚ), (530365 : ℚ), (478562 : ℚ), (397591 : ℚ), (342345 : ℚ), (15805 : ℚ)⟩⟩

def nearYear (v printedYear : Annual) : Prop :=
  inside printedYear.sales (1/2) v.sales ∧
  inside printedYear.gross (1/2) v.gross ∧
  inside printedYear.ebitda (1/2) v.ebitda ∧
  inside printedYear.profit (1/2) v.profit ∧
  inside printedYear.fcf (1/2) v.fcf ∧
  inside printedYear.capex (1/2) v.capex

def withinPrint (v : Books) : Prop :=
  nearYear v.fy24 amounts.fy24 ∧
  nearYear v.fy25 amounts.fy25 ∧
  nearYear v.fy26 amounts.fy26 ∧
  nearYear v.fy27 amounts.fy27 ∧
  nearYear v.fy28 amounts.fy28

theorem center_ok : withinPrint amounts := by
  unfold withinPrint nearYear inside
  decide +kernel

inductive Test where
  | yoySales2028
  | yoyGrossProfit2028
  | yoyEBITDA2028
  | yoyNetProfit2028
  | yoyFCF2028
  | yoyCAPEX2028
  | yoySales2027
  | yoyGrossProfit2027
  | yoyEBITDA2027
  | yoyNetProfit2027
  | yoyFCF2027
  | yoyCAPEX2027
  | yoySales2026
  | yoyGrossProfit2026
  | yoyEBITDA2026
  | yoyNetProfit2026
  | yoyFCF2026
  | yoyCAPEX2026
  | yoySales2025
  | yoyGrossProfit2025
  | yoyEBITDA2025
  | yoyNetProfit2025
  | yoyFCF2025
  | yoyCAPEX2025
  | rateEBITDA2028
  | rateNetProfit2028
  | rateEBITDA2027
  | rateNetProfit2027
  | rateEBITDA2026
  | rateNetProfit2026
  | rateEBITDA2025
  | rateNetProfit2025
  | rateEBITDA2024
  | rateNetProfit2024

def kept : Test → Bool
  | .yoySales2028 => true
  | .yoyGrossProfit2028 => false
  | .yoyEBITDA2028 => true
  | .yoyNetProfit2028 => false
  | .yoyFCF2028 => false
  | .yoyCAPEX2028 => false
  | .yoySales2027 => true
  | .yoyGrossProfit2027 => false
  | .yoyEBITDA2027 => false
  | .yoyNetProfit2027 => false
  | .yoyFCF2027 => false
  | .yoyCAPEX2027 => false
  | .yoySales2026 => true
  | .yoyGrossProfit2026 => true
  | .yoyEBITDA2026 => false
  | .yoyNetProfit2026 => true
  | .yoyFCF2026 => true
  | .yoyCAPEX2026 => true
  | .yoySales2025 => true
  | .yoyGrossProfit2025 => true
  | .yoyEBITDA2025 => true
  | .yoyNetProfit2025 => true
  | .yoyFCF2025 => true
  | .yoyCAPEX2025 => false
  | .rateEBITDA2028 => false
  | .rateNetProfit2028 => false
  | .rateEBITDA2027 => false
  | .rateNetProfit2027 => false
  | .rateEBITDA2026 => false
  | .rateNetProfit2026 => true
  | .rateEBITDA2025 => true
  | .rateNetProfit2025 => true
  | .rateEBITDA2024 => true
  | .rateNetProfit2024 => true

def rule : Test → Books → Prop
  | .yoySales2028, v => Linked ⟨(424153 : ℚ), (733933 : ℚ), (173 / 100 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy27.sales v.fy28.sales
  | .yoyGrossProfit2028, v => Linked ⟨(313347 : ℚ), (530365 : ℚ), (423 / 250 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy27.gross v.fy28.gross
  | .yoyEBITDA2028, v => Linked ⟨(281840 : ℚ), (478562 : ℚ), (849 / 500 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy27.ebitda v.fy28.ebitda
  | .yoyNetProfit2028, v => Linked ⟨(233714 : ℚ), (397591 : ℚ), (851 / 500 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy27.profit v.fy28.profit
  | .yoyFCF2028, v => Linked ⟨(181115 : ℚ), (342345 : ℚ), (237 / 125 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy27.fcf v.fy28.fcf
  | .yoyCAPEX2028, v => Linked ⟨(12285 : ℚ), (15805 : ℚ), (1301 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy27.capex v.fy28.capex
  | .yoySales2027, v => Linked ⟨(215938 : ℚ), (424153 : ℚ), (491 / 250 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy26.sales v.fy27.sales
  | .yoyGrossProfit2027, v => Linked ⟨(153994 : ℚ), (313347 : ℚ), (507 / 250 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy26.gross v.fy27.gross
  | .yoyEBITDA2027, v => Linked ⟨(140142 : ℚ), (281840 : ℚ), (101 / 50 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy26.ebitda v.fy27.ebitda
  | .yoyNetProfit2027, v => Linked ⟨(116996 : ℚ), (233714 : ℚ), (199 / 100 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy26.profit v.fy27.profit
  | .yoyFCF2027, v => Linked ⟨(96677 : ℚ), (181115 : ℚ), (1883 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy26.fcf v.fy27.fcf
  | .yoyCAPEX2027, v => Linked ⟨(6042 : ℚ), (12285 : ℚ), (2037 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy26.capex v.fy27.capex
  | .yoySales2026, v => Linked ⟨(130497 : ℚ), (215938 : ℚ), (331 / 200 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy25.sales v.fy26.sales
  | .yoyGrossProfit2026, v => Linked ⟨(98505 : ℚ), (153994 : ℚ), (1563 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy25.gross v.fy26.gross
  | .yoyEBITDA2026, v => Linked ⟨(88652 : ℚ), (140142 : ℚ), (1509 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy25.ebitda v.fy26.ebitda
  | .yoyNetProfit2026, v => Linked ⟨(74266 : ℚ), (116996 : ℚ), (63 / 40 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy25.profit v.fy26.profit
  | .yoyFCF2026, v => Linked ⟨(60855 : ℚ), (96677 : ℚ), (1589 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy25.fcf v.fy26.fcf
  | .yoyCAPEX2026, v => Linked ⟨(3236 : ℚ), (6042 : ℚ), (1867 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy25.capex v.fy26.capex
  | .yoySales2025, v => Linked ⟨(60922 : ℚ), (130497 : ℚ), (1071 / 500 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy24.sales v.fy25.sales
  | .yoyGrossProfit2025, v => Linked ⟨(44958 : ℚ), (98505 : ℚ), (2191 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy24.gross v.fy25.gross
  | .yoyEBITDA2025, v => Linked ⟨(38642 : ℚ), (88652 : ℚ), (1147 / 500 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy24.ebitda v.fy25.ebitda
  | .yoyNetProfit2025, v => Linked ⟨(32312 : ℚ), (74266 : ℚ), (1149 / 500 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy24.profit v.fy25.profit
  | .yoyFCF2025, v => Linked ⟨(27023 : ℚ), (60855 : ℚ), (563 / 250 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy24.fcf v.fy25.fcf
  | .yoyCAPEX2025, v => Linked ⟨(1069 : ℚ), (3236 : ℚ), (303 / 100 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy24.capex v.fy25.capex
  | .rateEBITDA2028, v => Linked ⟨(733933 : ℚ), (478562 : ℚ), (329 / 500 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy28.sales v.fy28.ebitda
  | .rateNetProfit2028, v => Linked ⟨(733933 : ℚ), (397591 : ℚ), (543 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy28.sales v.fy28.profit
  | .rateEBITDA2027, v => Linked ⟨(424153 : ℚ), (281840 : ℚ), (133 / 200 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy27.sales v.fy27.ebitda
  | .rateNetProfit2027, v => Linked ⟨(424153 : ℚ), (233714 : ℚ), (11 / 20 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy27.sales v.fy27.profit
  | .rateEBITDA2026, v => Linked ⟨(215938 : ℚ), (140142 : ℚ), (619 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy26.sales v.fy26.ebitda
  | .rateNetProfit2026, v => Linked ⟨(215938 : ℚ), (116996 : ℚ), (271 / 500 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy26.sales v.fy26.profit
  | .rateEBITDA2025, v => Linked ⟨(130497 : ℚ), (88652 : ℚ), (679 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy25.sales v.fy25.ebitda
  | .rateNetProfit2025, v => Linked ⟨(130497 : ℚ), (74266 : ℚ), (569 / 1000 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy25.sales v.fy25.profit
  | .rateEBITDA2024, v => Linked ⟨(60922 : ℚ), (38642 : ℚ), (317 / 500 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy24.sales v.fy24.ebitda
  | .rateNetProfit2024, v => Linked ⟨(60922 : ℚ), (32312 : ℚ), (53 / 100 : ℚ), (1 / 2 : ℚ), (1 / 2 : ℚ), (1 / 2000 : ℚ)⟩ v.fy24.sales v.fy24.profit

/-- One and the same set of 30 amounts satisfies all retained links, simultaneously. -/
theorem centerJoint (k : Test) (hk : kept k = true) : rule k amounts := by
  cases k <;> first | contradiction | (unfold rule Linked InBox inside; decide +kernel)

/-- Each rejected link is impossible on its own, even allowing all rounding slack. -/
theorem mustKeep (k : Test) (v : Books) (h : rule k v) : kept k = true := by
  cases k with
  | yoySales2028 => rfl
  | yoyGrossProfit2028 => exact False.elim (clash _ ReportModels.SourceAudit.November.yoyGrossProfit2028 _ _ h)
  | yoyEBITDA2028 => rfl
  | yoyNetProfit2028 => exact False.elim (clash _ ReportModels.SourceAudit.November.yoyNetProfit2028 _ _ h)
  | yoyFCF2028 => exact False.elim (clash _ ReportModels.SourceAudit.November.yoyFCF2028 _ _ h)
  | yoyCAPEX2028 => exact False.elim (clash _ ReportModels.SourceAudit.November.yoyCAPEX2028 _ _ h)
  | yoySales2027 => rfl
  | yoyGrossProfit2027 => exact False.elim (clash _ ReportModels.SourceAudit.November.yoyGrossProfit2027 _ _ h)
  | yoyEBITDA2027 => exact False.elim (clash _ ReportModels.SourceAudit.November.yoyEBITDA2027 _ _ h)
  | yoyNetProfit2027 => exact False.elim (clash _ ReportModels.SourceAudit.November.yoyNetProfit2027 _ _ h)
  | yoyFCF2027 => exact False.elim (clash _ ReportModels.SourceAudit.November.yoyFCF2027 _ _ h)
  | yoyCAPEX2027 => exact False.elim (clash _ ReportModels.SourceAudit.November.yoyCAPEX2027 _ _ h)
  | yoySales2026 => rfl
  | yoyGrossProfit2026 => rfl
  | yoyEBITDA2026 => exact False.elim (clash _ ReportModels.SourceAudit.November.yoyEBITDA2026 _ _ h)
  | yoyNetProfit2026 => rfl
  | yoyFCF2026 => rfl
  | yoyCAPEX2026 => rfl
  | yoySales2025 => rfl
  | yoyGrossProfit2025 => rfl
  | yoyEBITDA2025 => rfl
  | yoyNetProfit2025 => rfl
  | yoyFCF2025 => rfl
  | yoyCAPEX2025 => exact False.elim (clash _ ReportModels.SourceAudit.November.yoyCAPEX2025 _ _ h)
  | rateEBITDA2028 => exact False.elim (clash _ ReportModels.SourceAudit.November.rateEBITDA2028 _ _ h)
  | rateNetProfit2028 => exact False.elim (clash _ ReportModels.SourceAudit.November.rateNetProfit2028 _ _ h)
  | rateEBITDA2027 => exact False.elim (clash _ ReportModels.SourceAudit.November.rateEBITDA2027 _ _ h)
  | rateNetProfit2027 => exact False.elim (clash _ ReportModels.SourceAudit.November.rateNetProfit2027 _ _ h)
  | rateEBITDA2026 => exact False.elim (clash _ ReportModels.SourceAudit.November.rateEBITDA2026 _ _ h)
  | rateNetProfit2026 => rfl
  | rateEBITDA2025 => rfl
  | rateNetProfit2025 => rfl
  | rateEBITDA2024 => rfl
  | rateNetProfit2024 => rfl

def baseNeeded : Test → Books → ℚ
  | .yoySales2028, v => v.fy27.sales
  | .yoyGrossProfit2028, v => v.fy28.gross / (423 / 250 : ℚ)
  | .yoyEBITDA2028, v => v.fy27.ebitda
  | .yoyNetProfit2028, v => v.fy28.profit / (851 / 500 : ℚ)
  | .yoyFCF2028, v => v.fy28.fcf / (237 / 125 : ℚ)
  | .yoyCAPEX2028, v => v.fy28.capex / (1301 / 1000 : ℚ)
  | .yoySales2027, v => v.fy26.sales
  | .yoyGrossProfit2027, v => v.fy27.gross / (507 / 250 : ℚ)
  | .yoyEBITDA2027, v => v.fy27.ebitda / (101 / 50 : ℚ)
  | .yoyNetProfit2027, v => v.fy27.profit / (199 / 100 : ℚ)
  | .yoyFCF2027, v => v.fy27.fcf / (1883 / 1000 : ℚ)
  | .yoyCAPEX2027, v => v.fy27.capex / (2037 / 1000 : ℚ)
  | .yoySales2026, v => v.fy25.sales
  | .yoyGrossProfit2026, v => v.fy25.gross
  | .yoyEBITDA2026, v => v.fy26.ebitda / (1509 / 1000 : ℚ)
  | .yoyNetProfit2026, v => v.fy25.profit
  | .yoyFCF2026, v => v.fy25.fcf
  | .yoyCAPEX2026, v => v.fy25.capex
  | .yoySales2025, v => v.fy24.sales
  | .yoyGrossProfit2025, v => v.fy24.gross
  | .yoyEBITDA2025, v => v.fy24.ebitda
  | .yoyNetProfit2025, v => v.fy24.profit
  | .yoyFCF2025, v => v.fy24.fcf
  | .yoyCAPEX2025, v => v.fy25.capex / (303 / 100 : ℚ)
  | .rateEBITDA2028, v => v.fy28.ebitda / (329 / 500 : ℚ)
  | .rateNetProfit2028, v => v.fy28.profit / (543 / 1000 : ℚ)
  | .rateEBITDA2027, v => v.fy27.ebitda / (133 / 200 : ℚ)
  | .rateNetProfit2027, v => v.fy27.profit / (11 / 20 : ℚ)
  | .rateEBITDA2026, v => v.fy26.ebitda / (619 / 1000 : ℚ)
  | .rateNetProfit2026, v => v.fy26.sales
  | .rateEBITDA2025, v => v.fy25.sales
  | .rateNetProfit2025, v => v.fy25.sales
  | .rateEBITDA2024, v => v.fy24.sales
  | .rateNetProfit2024, v => v.fy24.sales

def changedBasis : Test → Books → ℚ → Prop
  | .yoySales2028, v, b => b = v.fy27.sales ∧ rule .yoySales2028 v
  | .yoyGrossProfit2028, v, b => 0 < b ∧ v.fy28.gross = b * (423 / 250 : ℚ)
  | .yoyEBITDA2028, v, b => b = v.fy27.ebitda ∧ rule .yoyEBITDA2028 v
  | .yoyNetProfit2028, v, b => 0 < b ∧ v.fy28.profit = b * (851 / 500 : ℚ)
  | .yoyFCF2028, v, b => 0 < b ∧ v.fy28.fcf = b * (237 / 125 : ℚ)
  | .yoyCAPEX2028, v, b => 0 < b ∧ v.fy28.capex = b * (1301 / 1000 : ℚ)
  | .yoySales2027, v, b => b = v.fy26.sales ∧ rule .yoySales2027 v
  | .yoyGrossProfit2027, v, b => 0 < b ∧ v.fy27.gross = b * (507 / 250 : ℚ)
  | .yoyEBITDA2027, v, b => 0 < b ∧ v.fy27.ebitda = b * (101 / 50 : ℚ)
  | .yoyNetProfit2027, v, b => 0 < b ∧ v.fy27.profit = b * (199 / 100 : ℚ)
  | .yoyFCF2027, v, b => 0 < b ∧ v.fy27.fcf = b * (1883 / 1000 : ℚ)
  | .yoyCAPEX2027, v, b => 0 < b ∧ v.fy27.capex = b * (2037 / 1000 : ℚ)
  | .yoySales2026, v, b => b = v.fy25.sales ∧ rule .yoySales2026 v
  | .yoyGrossProfit2026, v, b => b = v.fy25.gross ∧ rule .yoyGrossProfit2026 v
  | .yoyEBITDA2026, v, b => 0 < b ∧ v.fy26.ebitda = b * (1509 / 1000 : ℚ)
  | .yoyNetProfit2026, v, b => b = v.fy25.profit ∧ rule .yoyNetProfit2026 v
  | .yoyFCF2026, v, b => b = v.fy25.fcf ∧ rule .yoyFCF2026 v
  | .yoyCAPEX2026, v, b => b = v.fy25.capex ∧ rule .yoyCAPEX2026 v
  | .yoySales2025, v, b => b = v.fy24.sales ∧ rule .yoySales2025 v
  | .yoyGrossProfit2025, v, b => b = v.fy24.gross ∧ rule .yoyGrossProfit2025 v
  | .yoyEBITDA2025, v, b => b = v.fy24.ebitda ∧ rule .yoyEBITDA2025 v
  | .yoyNetProfit2025, v, b => b = v.fy24.profit ∧ rule .yoyNetProfit2025 v
  | .yoyFCF2025, v, b => b = v.fy24.fcf ∧ rule .yoyFCF2025 v
  | .yoyCAPEX2025, v, b => 0 < b ∧ v.fy25.capex = b * (303 / 100 : ℚ)
  | .rateEBITDA2028, v, b => 0 < b ∧ v.fy28.ebitda = b * (329 / 500 : ℚ)
  | .rateNetProfit2028, v, b => 0 < b ∧ v.fy28.profit = b * (543 / 1000 : ℚ)
  | .rateEBITDA2027, v, b => 0 < b ∧ v.fy27.ebitda = b * (133 / 200 : ℚ)
  | .rateNetProfit2027, v, b => 0 < b ∧ v.fy27.profit = b * (11 / 20 : ℚ)
  | .rateEBITDA2026, v, b => 0 < b ∧ v.fy26.ebitda = b * (619 / 1000 : ℚ)
  | .rateNetProfit2026, v, b => b = v.fy26.sales ∧ rule .rateNetProfit2026 v
  | .rateEBITDA2025, v, b => b = v.fy25.sales ∧ rule .rateEBITDA2025 v
  | .rateNetProfit2025, v, b => b = v.fy25.sales ∧ rule .rateNetProfit2025 v
  | .rateEBITDA2024, v, b => b = v.fy24.sales ∧ rule .rateEBITDA2024 v
  | .rateNetProfit2024, v, b => b = v.fy24.sales ∧ rule .rateNetProfit2024 v

theorem conditional_denominators (k : Test) :
    changedBasis k amounts (baseNeeded k amounts) := by
  cases k <;> first | (exact ⟨rfl, centerJoint _ (by rfl)⟩) | (unfold changedBasis; decide +kernel)

end ReportModels.NovemberTable
