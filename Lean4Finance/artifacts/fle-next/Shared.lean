import Init
namespace Shared
set_option maxRecDepth 4096
set_option maxHeartbeats 1600000
structure Series where
  s2023Q1QN : Int
  s2023Q1QO : Int
  s2023Q1QP : Int
  s2023Q1QR : Int
  s2023Q1QT : Int
  s2023Q2QN : Int
  s2023Q2QO : Int
  s2023Q2QP : Int
  s2023Q2QR : Int
  s2023Q2QT : Int
  s2023Q3QN : Int
  s2023Q3QO : Int
  s2023Q3QP : Int
  s2023Q3QR : Int
  s2023Q3QT : Int
  s2023Q4QN : Int
  s2023Q4QO : Int
  s2023Q4QP : Int
  s2023Q4QR : Int
  s2023Q4QT : Int
  s2024Q1QN : Int
  s2024Q1QO : Int
  s2024Q1QP : Int
  s2024Q1QR : Int
  s2024Q1QT : Int
  s2024Q2QN : Int
  s2024Q2QO : Int
  s2024Q2QP : Int
  s2024Q2QR : Int
  s2024Q2QT : Int
  s2024Q3QN : Int
  s2024Q3QO : Int
  s2024Q3QP : Int
  s2024Q3QR : Int
  s2024Q3QT : Int
  s2024Q4QN : Int
  s2024Q4QO : Int
  s2024Q4QP : Int
  s2024Q4QR : Int
  s2024Q4QT : Int
  s2025Q1QN : Int
  s2025Q1QO : Int
  s2025Q1QP : Int
  s2025Q1QR : Int
  s2025Q1QT : Int
  s2025Q2QN : Int
  s2025Q2QO : Int
  s2025Q2QP : Int
  s2025Q2QR : Int
  s2025Q2QT : Int
  s2025Q3QN : Int
  s2025Q3QO : Int
  s2025Q3QP : Int
  s2025Q3QR : Int
  s2025Q3QT : Int
  s2025Q4QN : Int
  s2025Q4QO : Int
  s2025Q4QP : Int
  s2025Q4QR : Int
  s2025Q4QT : Int
  s2026Q1QN : Int
  s2026Q1QO : Int
  s2026Q1QP : Int
  s2026Q1QR : Int
  s2026Q1QT : Int
  s2026Q2QN : Int
  s2026Q2QO : Int
  s2026Q2QP : Int
  s2026Q2QR : Int
  s2026Q2QT : Int
def witness : Series where
  s2023Q1QN := 5709499999
  s2023Q1QO := 7226500001
  s2023Q1QP := 7307499997
  s2023Q1QR := 28645499999
  s2023Q1QT := 1597999998
  s2023Q2QN := 7788499999
  s2023Q2QO := 9392000000
  s2023Q2QP := 9293000000
  s2023Q2QR := 31999000002
  s2023Q2QT := 1504500001
  s2023Q3QN := 11582500005
  s2023Q3QO := 13748000000
  s2023Q3QP := 14020000004
  s2023Q3QR := 34146000000
  s2023Q3QT := 2437499999
  s2023Q4QN := 14017000000
  s2023Q4QO := 16384000000
  s2023Q4QP := 16807500001
  s2023Q4QR := 40111000000
  s2023Q4QT := 2790500001
  s2024Q1QN := 12369000000
  s2024Q1QO := 13817500003
  s2024Q1QP := 14182500001
  s2024Q1QR := 36455000002
  s2024Q1QT := 1813500001
  s2024Q2QN := 13464500001
  s2024Q2QO := 14847499999
  s2024Q2QP := 15106000000
  s2024Q2QR := 39071499999
  s2024Q2QT := 1641499999
  s2024Q3QN := 15688499999
  s2024Q3QO := 17350499999
  s2024Q3QP := 17822000000
  s2024Q3QR := 40589000000
  s2024Q3QT := 2133500001
  s2024Q4QN := 20838000000
  s2024Q4QO := 23364500001
  s2024Q4QP := 23552500001
  s2024Q4QR := 48385000000
  s2024Q4QT := 2714500001
  s2025Q1QN := 16643500001
  s2025Q1QO := 17555000002
  s2025Q1QP := 18381500001
  s2025Q1QR := 42314499999
  s2025Q1QT := 1738000000
  s2025Q2QN := 18337499999
  s2025Q2QO := 20441499999
  s2025Q2QP := 20534000000
  s2025Q2QR := 47515500003
  s2025Q2QT := 2196500001
  s2025Q3QN := 2709000000
  s2025Q3QO := 20534500001
  s2025Q3QP := 21662500001
  s2025Q3QR := 51242499999
  s2025Q3QT := 18953500001
  s2025Q4QN := 22767500001
  s2025Q4QO := 24744500001
  s2025Q4QP := 25353500001
  s2025Q4QR := 59893000000
  s2025Q4QT := 2586000000
  s2026Q1QN := 26772500001
  s2026Q1QO := 22871500001
  s2026Q1QP := 21752000000
  s2026Q1QR := 56310500001
  s2026Q1QT := -5020500001
  s2026Q2QN := 15848000000
  s2026Q2QO := 18775000000
  s2026Q2QP := 18755500001
  s2026Q2QR := 60800500001
  s2026Q2QT := 2907500001
abbrev fits (actual displayed : Int) : Prop := displayed - 500000 < actual ∧ actual < displayed + 500000
-- USD, strict half-million interval. 2023Q1-release-Q-R, 2023Q1-release-Q-O, 2023Q1-release-Q-P, 2023Q1-release-Q-T, 2023Q1-release-Q-N, 2023Q1-filing-Q-R, 2023Q1-filing-Q-O, 2023Q1-filing-Q-P, 2023Q1-filing-Q-T, 2023Q1-filing-Q-N
abbrev valid_2023Q1 (m : Series) : Prop :=
  m.s2023Q1QN = m.s2023Q1QP - m.s2023Q1QT ∧
  fits (m.s2023Q1QR) (28645000000) ∧
  fits (m.s2023Q1QO) (7227000000) ∧
  fits (m.s2023Q1QP) (7307000000) ∧
  fits (m.s2023Q1QT) (1598000000) ∧
  fits (m.s2023Q1QN) (5709000000) ∧
  fits (m.s2023Q1QR) (28645000000) ∧
  fits (m.s2023Q1QO) (7227000000) ∧
  fits (m.s2023Q1QP) (7307000000) ∧
  fits (m.s2023Q1QT) (1598000000) ∧
  fits (m.s2023Q1QN) (5709000000)
-- USD, strict half-million interval. 2023Q2-release-Q-R, 2023Q2-release-Y-R, 2023Q2-release-Q-O, 2023Q2-release-Y-O, 2023Q2-release-Q-P, 2023Q2-release-Y-P, 2023Q2-release-Q-T, 2023Q2-release-Y-T, 2023Q2-release-Q-N, 2023Q2-release-Y-N, 2023Q2-filing-Q-R, 2023Q2-filing-Y-R, 2023Q2-filing-Q-O, 2023Q2-filing-Y-O, 2023Q2-filing-Q-P, 2023Q2-filing-Y-P, 2023Q2-filing-Q-T, 2023Q2-filing-Y-T, 2023Q2-filing-Q-N, 2023Q2-filing-Y-N
abbrev valid_2023Q2 (m : Series) : Prop :=
  m.s2023Q2QN = m.s2023Q2QP - m.s2023Q2QT ∧
  fits (m.s2023Q2QR) (31999000000) ∧
  fits (m.s2023Q1QR + m.s2023Q2QR) (60645000000) ∧
  fits (m.s2023Q2QO) (9392000000) ∧
  fits (m.s2023Q1QO + m.s2023Q2QO) (16619000000) ∧
  fits (m.s2023Q2QP) (9293000000) ∧
  fits (m.s2023Q1QP + m.s2023Q2QP) (16600000000) ∧
  fits (m.s2023Q2QT) (1505000000) ∧
  fits (m.s2023Q1QT + m.s2023Q2QT) (3102000000) ∧
  fits (m.s2023Q2QN) (7788000000) ∧
  fits (m.s2023Q1QN + m.s2023Q2QN) (13498000000) ∧
  fits (m.s2023Q2QR) (31999000000) ∧
  fits (m.s2023Q1QR + m.s2023Q2QR) (60645000000) ∧
  fits (m.s2023Q2QO) (9392000000) ∧
  fits (m.s2023Q1QO + m.s2023Q2QO) (16619000000) ∧
  fits (m.s2023Q2QP) (9293000000) ∧
  fits (m.s2023Q1QP + m.s2023Q2QP) (16600000000) ∧
  fits (m.s2023Q2QT) (1505000000) ∧
  fits (m.s2023Q1QT + m.s2023Q2QT) (3102000000) ∧
  fits (m.s2023Q2QN) (7788000000) ∧
  fits (m.s2023Q1QN + m.s2023Q2QN) (13498000000)
-- USD, strict half-million interval. 2023Q3-release-Q-R, 2023Q3-release-Y-R, 2023Q3-release-Q-O, 2023Q3-release-Y-O, 2023Q3-release-Q-P, 2023Q3-release-Y-P, 2023Q3-release-Q-T, 2023Q3-release-Y-T, 2023Q3-release-Q-N, 2023Q3-release-Y-N, 2023Q3-filing-Q-R, 2023Q3-filing-Y-R, 2023Q3-filing-Q-O, 2023Q3-filing-Y-O, 2023Q3-filing-Q-P, 2023Q3-filing-Y-P, 2023Q3-filing-Q-T, 2023Q3-filing-Y-T, 2023Q3-filing-Q-N, 2023Q3-filing-Y-N
abbrev valid_2023Q3 (m : Series) : Prop :=
  m.s2023Q3QN = m.s2023Q3QP - m.s2023Q3QT ∧
  fits (m.s2023Q3QR) (34146000000) ∧
  fits (m.s2023Q1QR + m.s2023Q2QR + m.s2023Q3QR) (94791000000) ∧
  fits (m.s2023Q3QO) (13748000000) ∧
  fits (m.s2023Q1QO + m.s2023Q2QO + m.s2023Q3QO) (30367000000) ∧
  fits (m.s2023Q3QP) (14020000000) ∧
  fits (m.s2023Q1QP + m.s2023Q2QP + m.s2023Q3QP) (30621000000) ∧
  fits (m.s2023Q3QT) (2437000000) ∧
  fits (m.s2023Q1QT + m.s2023Q2QT + m.s2023Q3QT) (5540000000) ∧
  fits (m.s2023Q3QN) (11583000000) ∧
  fits (m.s2023Q1QN + m.s2023Q2QN + m.s2023Q3QN) (25081000000) ∧
  fits (m.s2023Q3QR) (34146000000) ∧
  fits (m.s2023Q1QR + m.s2023Q2QR + m.s2023Q3QR) (94791000000) ∧
  fits (m.s2023Q3QO) (13748000000) ∧
  fits (m.s2023Q1QO + m.s2023Q2QO + m.s2023Q3QO) (30367000000) ∧
  fits (m.s2023Q3QP) (14020000000) ∧
  fits (m.s2023Q1QP + m.s2023Q2QP + m.s2023Q3QP) (30621000000) ∧
  fits (m.s2023Q3QT) (2437000000) ∧
  fits (m.s2023Q1QT + m.s2023Q2QT + m.s2023Q3QT) (5540000000) ∧
  fits (m.s2023Q3QN) (11583000000) ∧
  fits (m.s2023Q1QN + m.s2023Q2QN + m.s2023Q3QN) (25081000000)
-- USD, strict half-million interval. 2023Q4-release-Q-R, 2023Q4-release-Y-R, 2023Q4-release-Q-O, 2023Q4-release-Y-O, 2023Q4-release-Q-P, 2023Q4-release-Y-P, 2023Q4-release-Q-T, 2023Q4-release-Y-T, 2023Q4-release-Q-N, 2023Q4-release-Y-N, 2023Q4-filing-Y-R, 2023Q4-filing-Y-O, 2023Q4-filing-Y-P, 2023Q4-filing-Y-T, 2023Q4-filing-Y-N
abbrev valid_2023Q4 (m : Series) : Prop :=
  m.s2023Q4QN = m.s2023Q4QP - m.s2023Q4QT ∧
  fits (m.s2023Q4QR) (40111000000) ∧
  fits (m.s2023Q1QR + m.s2023Q2QR + m.s2023Q3QR + m.s2023Q4QR) (134902000000) ∧
  fits (m.s2023Q4QO) (16384000000) ∧
  fits (m.s2023Q1QO + m.s2023Q2QO + m.s2023Q3QO + m.s2023Q4QO) (46751000000) ∧
  fits (m.s2023Q4QP) (16808000000) ∧
  fits (m.s2023Q1QP + m.s2023Q2QP + m.s2023Q3QP + m.s2023Q4QP) (47428000000) ∧
  fits (m.s2023Q4QT) (2791000000) ∧
  fits (m.s2023Q1QT + m.s2023Q2QT + m.s2023Q3QT + m.s2023Q4QT) (8330000000) ∧
  fits (m.s2023Q4QN) (14017000000) ∧
  fits (m.s2023Q1QN + m.s2023Q2QN + m.s2023Q3QN + m.s2023Q4QN) (39098000000) ∧
  fits (m.s2023Q1QR + m.s2023Q2QR + m.s2023Q3QR + m.s2023Q4QR) (134902000000) ∧
  fits (m.s2023Q1QO + m.s2023Q2QO + m.s2023Q3QO + m.s2023Q4QO) (46751000000) ∧
  fits (m.s2023Q1QP + m.s2023Q2QP + m.s2023Q3QP + m.s2023Q4QP) (47428000000) ∧
  fits (m.s2023Q1QT + m.s2023Q2QT + m.s2023Q3QT + m.s2023Q4QT) (8330000000) ∧
  fits (m.s2023Q1QN + m.s2023Q2QN + m.s2023Q3QN + m.s2023Q4QN) (39098000000)
-- USD, strict half-million interval. 2024Q1-release-Q-R, 2024Q1-release-Q-O, 2024Q1-release-Q-P, 2024Q1-release-Q-T, 2024Q1-release-Q-N, 2024Q1-filing-Q-R, 2024Q1-filing-Q-O, 2024Q1-filing-Q-P, 2024Q1-filing-Q-T, 2024Q1-filing-Q-N
abbrev valid_2024Q1 (m : Series) : Prop :=
  m.s2024Q1QN = m.s2024Q1QP - m.s2024Q1QT ∧
  fits (m.s2024Q1QR) (36455000000) ∧
  fits (m.s2024Q1QO) (13818000000) ∧
  fits (m.s2024Q1QP) (14183000000) ∧
  fits (m.s2024Q1QT) (1814000000) ∧
  fits (m.s2024Q1QN) (12369000000) ∧
  fits (m.s2024Q1QR) (36455000000) ∧
  fits (m.s2024Q1QO) (13818000000) ∧
  fits (m.s2024Q1QP) (14183000000) ∧
  fits (m.s2024Q1QT) (1814000000) ∧
  fits (m.s2024Q1QN) (12369000000)
-- USD, strict half-million interval. 2024Q2-release-Q-R, 2024Q2-release-Y-R, 2024Q2-release-Q-O, 2024Q2-release-Y-O, 2024Q2-release-Q-P, 2024Q2-release-Y-P, 2024Q2-release-Q-T, 2024Q2-release-Y-T, 2024Q2-release-Q-N, 2024Q2-release-Y-N, 2024Q2-filing-Q-R, 2024Q2-filing-Y-R, 2024Q2-filing-Q-O, 2024Q2-filing-Y-O, 2024Q2-filing-Q-P, 2024Q2-filing-Y-P, 2024Q2-filing-Q-T, 2024Q2-filing-Y-T, 2024Q2-filing-Q-N, 2024Q2-filing-Y-N
abbrev valid_2024Q2 (m : Series) : Prop :=
  m.s2024Q2QN = m.s2024Q2QP - m.s2024Q2QT ∧
  fits (m.s2024Q2QR) (39071000000) ∧
  fits (m.s2024Q1QR + m.s2024Q2QR) (75527000000) ∧
  fits (m.s2024Q2QO) (14847000000) ∧
  fits (m.s2024Q1QO + m.s2024Q2QO) (28665000000) ∧
  fits (m.s2024Q2QP) (15106000000) ∧
  fits (m.s2024Q1QP + m.s2024Q2QP) (29289000000) ∧
  fits (m.s2024Q2QT) (1641000000) ∧
  fits (m.s2024Q1QT + m.s2024Q2QT) (3455000000) ∧
  fits (m.s2024Q2QN) (13465000000) ∧
  fits (m.s2024Q1QN + m.s2024Q2QN) (25834000000) ∧
  fits (m.s2024Q2QR) (39071000000) ∧
  fits (m.s2024Q1QR + m.s2024Q2QR) (75527000000) ∧
  fits (m.s2024Q2QO) (14847000000) ∧
  fits (m.s2024Q1QO + m.s2024Q2QO) (28665000000) ∧
  fits (m.s2024Q2QP) (15106000000) ∧
  fits (m.s2024Q1QP + m.s2024Q2QP) (29289000000) ∧
  fits (m.s2024Q2QT) (1641000000) ∧
  fits (m.s2024Q1QT + m.s2024Q2QT) (3455000000) ∧
  fits (m.s2024Q2QN) (13465000000) ∧
  fits (m.s2024Q1QN + m.s2024Q2QN) (25834000000)
-- USD, strict half-million interval. 2024Q3-release-Q-R, 2024Q3-release-Y-R, 2024Q3-release-Q-O, 2024Q3-release-Y-O, 2024Q3-release-Q-P, 2024Q3-release-Y-P, 2024Q3-release-Q-T, 2024Q3-release-Y-T, 2024Q3-release-Q-N, 2024Q3-release-Y-N, 2024Q3-filing-Q-R, 2024Q3-filing-Y-R, 2024Q3-filing-Q-O, 2024Q3-filing-Y-O, 2024Q3-filing-Q-P, 2024Q3-filing-Y-P, 2024Q3-filing-Q-T, 2024Q3-filing-Y-T, 2024Q3-filing-Q-N, 2024Q3-filing-Y-N
abbrev valid_2024Q3 (m : Series) : Prop :=
  m.s2024Q3QN = m.s2024Q3QP - m.s2024Q3QT ∧
  fits (m.s2024Q3QR) (40589000000) ∧
  fits (m.s2024Q1QR + m.s2024Q2QR + m.s2024Q3QR) (116116000000) ∧
  fits (m.s2024Q3QO) (17350000000) ∧
  fits (m.s2024Q1QO + m.s2024Q2QO + m.s2024Q3QO) (46016000000) ∧
  fits (m.s2024Q3QP) (17822000000) ∧
  fits (m.s2024Q1QP + m.s2024Q2QP + m.s2024Q3QP) (47111000000) ∧
  fits (m.s2024Q3QT) (2134000000) ∧
  fits (m.s2024Q1QT + m.s2024Q2QT + m.s2024Q3QT) (5589000000) ∧
  fits (m.s2024Q3QN) (15688000000) ∧
  fits (m.s2024Q1QN + m.s2024Q2QN + m.s2024Q3QN) (41522000000) ∧
  fits (m.s2024Q3QR) (40589000000) ∧
  fits (m.s2024Q1QR + m.s2024Q2QR + m.s2024Q3QR) (116116000000) ∧
  fits (m.s2024Q3QO) (17350000000) ∧
  fits (m.s2024Q1QO + m.s2024Q2QO + m.s2024Q3QO) (46016000000) ∧
  fits (m.s2024Q3QP) (17822000000) ∧
  fits (m.s2024Q1QP + m.s2024Q2QP + m.s2024Q3QP) (47111000000) ∧
  fits (m.s2024Q3QT) (2134000000) ∧
  fits (m.s2024Q1QT + m.s2024Q2QT + m.s2024Q3QT) (5589000000) ∧
  fits (m.s2024Q3QN) (15688000000) ∧
  fits (m.s2024Q1QN + m.s2024Q2QN + m.s2024Q3QN) (41522000000)
-- USD, strict half-million interval. 2024Q4-release-Q-R, 2024Q4-release-Y-R, 2024Q4-release-Q-O, 2024Q4-release-Y-O, 2024Q4-release-Q-P, 2024Q4-release-Y-P, 2024Q4-release-Q-T, 2024Q4-release-Y-T, 2024Q4-release-Q-N, 2024Q4-release-Y-N, 2024Q4-filing-Y-R, 2024Q4-filing-Y-O, 2024Q4-filing-Y-P, 2024Q4-filing-Y-T, 2024Q4-filing-Y-N
abbrev valid_2024Q4 (m : Series) : Prop :=
  m.s2024Q4QN = m.s2024Q4QP - m.s2024Q4QT ∧
  fits (m.s2024Q4QR) (48385000000) ∧
  fits (m.s2024Q1QR + m.s2024Q2QR + m.s2024Q3QR + m.s2024Q4QR) (164501000000) ∧
  fits (m.s2024Q4QO) (23365000000) ∧
  fits (m.s2024Q1QO + m.s2024Q2QO + m.s2024Q3QO + m.s2024Q4QO) (69380000000) ∧
  fits (m.s2024Q4QP) (23553000000) ∧
  fits (m.s2024Q1QP + m.s2024Q2QP + m.s2024Q3QP + m.s2024Q4QP) (70663000000) ∧
  fits (m.s2024Q4QT) (2715000000) ∧
  fits (m.s2024Q1QT + m.s2024Q2QT + m.s2024Q3QT + m.s2024Q4QT) (8303000000) ∧
  fits (m.s2024Q4QN) (20838000000) ∧
  fits (m.s2024Q1QN + m.s2024Q2QN + m.s2024Q3QN + m.s2024Q4QN) (62360000000) ∧
  fits (m.s2024Q1QR + m.s2024Q2QR + m.s2024Q3QR + m.s2024Q4QR) (164501000000) ∧
  fits (m.s2024Q1QO + m.s2024Q2QO + m.s2024Q3QO + m.s2024Q4QO) (69380000000) ∧
  fits (m.s2024Q1QP + m.s2024Q2QP + m.s2024Q3QP + m.s2024Q4QP) (70663000000) ∧
  fits (m.s2024Q1QT + m.s2024Q2QT + m.s2024Q3QT + m.s2024Q4QT) (8303000000) ∧
  fits (m.s2024Q1QN + m.s2024Q2QN + m.s2024Q3QN + m.s2024Q4QN) (62360000000)
-- USD, strict half-million interval. 2025Q1-release-Q-R, 2025Q1-release-Q-O, 2025Q1-release-Q-P, 2025Q1-release-Q-T, 2025Q1-release-Q-N, 2025Q1-filing-Q-R, 2025Q1-filing-Q-O, 2025Q1-filing-Q-P, 2025Q1-filing-Q-T, 2025Q1-filing-Q-N
abbrev valid_2025Q1 (m : Series) : Prop :=
  m.s2025Q1QN = m.s2025Q1QP - m.s2025Q1QT ∧
  fits (m.s2025Q1QR) (42314000000) ∧
  fits (m.s2025Q1QO) (17555000000) ∧
  fits (m.s2025Q1QP) (18382000000) ∧
  fits (m.s2025Q1QT) (1738000000) ∧
  fits (m.s2025Q1QN) (16644000000) ∧
  fits (m.s2025Q1QR) (42314000000) ∧
  fits (m.s2025Q1QO) (17555000000) ∧
  fits (m.s2025Q1QP) (18382000000) ∧
  fits (m.s2025Q1QT) (1738000000) ∧
  fits (m.s2025Q1QN) (16644000000)
-- USD, strict half-million interval. 2025Q2-release-Q-R, 2025Q2-release-Y-R, 2025Q2-release-Q-O, 2025Q2-release-Y-O, 2025Q2-release-Q-P, 2025Q2-release-Y-P, 2025Q2-release-Q-T, 2025Q2-release-Y-T, 2025Q2-release-Q-N, 2025Q2-release-Y-N, 2025Q2-filing-Q-R, 2025Q2-filing-Y-R, 2025Q2-filing-Q-O, 2025Q2-filing-Y-O, 2025Q2-filing-Q-P, 2025Q2-filing-Y-P, 2025Q2-filing-Q-T, 2025Q2-filing-Y-T, 2025Q2-filing-Q-N, 2025Q2-filing-Y-N
abbrev valid_2025Q2 (m : Series) : Prop :=
  m.s2025Q2QN = m.s2025Q2QP - m.s2025Q2QT ∧
  fits (m.s2025Q2QR) (47516000000) ∧
  fits (m.s2025Q1QR + m.s2025Q2QR) (89830000000) ∧
  fits (m.s2025Q2QO) (20441000000) ∧
  fits (m.s2025Q1QO + m.s2025Q2QO) (37997000000) ∧
  fits (m.s2025Q2QP) (20534000000) ∧
  fits (m.s2025Q1QP + m.s2025Q2QP) (38916000000) ∧
  fits (m.s2025Q2QT) (2197000000) ∧
  fits (m.s2025Q1QT + m.s2025Q2QT) (3935000000) ∧
  fits (m.s2025Q2QN) (18337000000) ∧
  fits (m.s2025Q1QN + m.s2025Q2QN) (34981000000) ∧
  fits (m.s2025Q2QR) (47516000000) ∧
  fits (m.s2025Q1QR + m.s2025Q2QR) (89830000000) ∧
  fits (m.s2025Q2QO) (20441000000) ∧
  fits (m.s2025Q1QO + m.s2025Q2QO) (37997000000) ∧
  fits (m.s2025Q2QP) (20534000000) ∧
  fits (m.s2025Q1QP + m.s2025Q2QP) (38916000000) ∧
  fits (m.s2025Q2QT) (2197000000) ∧
  fits (m.s2025Q1QT + m.s2025Q2QT) (3935000000) ∧
  fits (m.s2025Q2QN) (18337000000) ∧
  fits (m.s2025Q1QN + m.s2025Q2QN) (34981000000)
-- USD, strict half-million interval. 2025Q3-release-Q-R, 2025Q3-release-Y-R, 2025Q3-release-Q-O, 2025Q3-release-Y-O, 2025Q3-release-Q-P, 2025Q3-release-Y-P, 2025Q3-release-Q-T, 2025Q3-release-Y-T, 2025Q3-release-Q-N, 2025Q3-release-Y-N, 2025Q3-filing-Q-R, 2025Q3-filing-Y-R, 2025Q3-filing-Q-O, 2025Q3-filing-Y-O, 2025Q3-filing-Q-P, 2025Q3-filing-Y-P, 2025Q3-filing-Q-T, 2025Q3-filing-Y-T, 2025Q3-filing-Q-N, 2025Q3-filing-Y-N
abbrev valid_2025Q3 (m : Series) : Prop :=
  m.s2025Q3QN = m.s2025Q3QP - m.s2025Q3QT ∧
  fits (m.s2025Q3QR) (51242000000) ∧
  fits (m.s2025Q1QR + m.s2025Q2QR + m.s2025Q3QR) (141073000000) ∧
  fits (m.s2025Q3QO) (20535000000) ∧
  fits (m.s2025Q1QO + m.s2025Q2QO + m.s2025Q3QO) (58531000000) ∧
  fits (m.s2025Q3QP) (21663000000) ∧
  fits (m.s2025Q1QP + m.s2025Q2QP + m.s2025Q3QP) (60578000000) ∧
  fits (m.s2025Q3QT) (18954000000) ∧
  fits (m.s2025Q1QT + m.s2025Q2QT + m.s2025Q3QT) (22888000000) ∧
  fits (m.s2025Q3QN) (2709000000) ∧
  fits (m.s2025Q1QN + m.s2025Q2QN + m.s2025Q3QN) (37690000000) ∧
  fits (m.s2025Q3QR) (51242000000) ∧
  fits (m.s2025Q1QR + m.s2025Q2QR + m.s2025Q3QR) (141073000000) ∧
  fits (m.s2025Q3QO) (20535000000) ∧
  fits (m.s2025Q1QO + m.s2025Q2QO + m.s2025Q3QO) (58531000000) ∧
  fits (m.s2025Q3QP) (21663000000) ∧
  fits (m.s2025Q1QP + m.s2025Q2QP + m.s2025Q3QP) (60578000000) ∧
  fits (m.s2025Q3QT) (18954000000) ∧
  fits (m.s2025Q1QT + m.s2025Q2QT + m.s2025Q3QT) (22888000000) ∧
  fits (m.s2025Q3QN) (2709000000) ∧
  fits (m.s2025Q1QN + m.s2025Q2QN + m.s2025Q3QN) (37690000000)
-- USD, strict half-million interval. 2025Q4-release-Q-R, 2025Q4-release-Y-R, 2025Q4-release-Q-O, 2025Q4-release-Y-O, 2025Q4-release-Q-P, 2025Q4-release-Y-P, 2025Q4-release-Q-T, 2025Q4-release-Y-T, 2025Q4-release-Q-N, 2025Q4-release-Y-N, 2025Q4-filing-Y-R, 2025Q4-filing-Y-O, 2025Q4-filing-Y-P, 2025Q4-filing-Y-T, 2025Q4-filing-Y-N
abbrev valid_2025Q4 (m : Series) : Prop :=
  m.s2025Q4QN = m.s2025Q4QP - m.s2025Q4QT ∧
  fits (m.s2025Q4QR) (59893000000) ∧
  fits (m.s2025Q1QR + m.s2025Q2QR + m.s2025Q3QR + m.s2025Q4QR) (200966000000) ∧
  fits (m.s2025Q4QO) (24745000000) ∧
  fits (m.s2025Q1QO + m.s2025Q2QO + m.s2025Q3QO + m.s2025Q4QO) (83276000000) ∧
  fits (m.s2025Q4QP) (25354000000) ∧
  fits (m.s2025Q1QP + m.s2025Q2QP + m.s2025Q3QP + m.s2025Q4QP) (85932000000) ∧
  fits (m.s2025Q4QT) (2586000000) ∧
  fits (m.s2025Q1QT + m.s2025Q2QT + m.s2025Q3QT + m.s2025Q4QT) (25474000000) ∧
  fits (m.s2025Q4QN) (22768000000) ∧
  fits (m.s2025Q1QN + m.s2025Q2QN + m.s2025Q3QN + m.s2025Q4QN) (60458000000) ∧
  fits (m.s2025Q1QR + m.s2025Q2QR + m.s2025Q3QR + m.s2025Q4QR) (200966000000) ∧
  fits (m.s2025Q1QO + m.s2025Q2QO + m.s2025Q3QO + m.s2025Q4QO) (83276000000) ∧
  fits (m.s2025Q1QP + m.s2025Q2QP + m.s2025Q3QP + m.s2025Q4QP) (85932000000) ∧
  fits (m.s2025Q1QT + m.s2025Q2QT + m.s2025Q3QT + m.s2025Q4QT) (25474000000) ∧
  fits (m.s2025Q1QN + m.s2025Q2QN + m.s2025Q3QN + m.s2025Q4QN) (60458000000)
-- USD, strict half-million interval. 2026Q1-release-Q-R, 2026Q1-release-Q-O, 2026Q1-release-Q-P, 2026Q1-release-Q-T, 2026Q1-release-Q-N, 2026Q1-filing-Q-R, 2026Q1-filing-Q-O, 2026Q1-filing-Q-P, 2026Q1-filing-Q-T, 2026Q1-filing-Q-N
abbrev valid_2026Q1 (m : Series) : Prop :=
  m.s2026Q1QN = m.s2026Q1QP - m.s2026Q1QT ∧
  fits (m.s2026Q1QR) (56311000000) ∧
  fits (m.s2026Q1QO) (22872000000) ∧
  fits (m.s2026Q1QP) (21752000000) ∧
  fits (m.s2026Q1QT) (-5021000000) ∧
  fits (m.s2026Q1QN) (26773000000) ∧
  fits (m.s2026Q1QR) (56311000000) ∧
  fits (m.s2026Q1QO) (22872000000) ∧
  fits (m.s2026Q1QP) (21752000000) ∧
  fits (m.s2026Q1QT) (-5021000000) ∧
  fits (m.s2026Q1QN) (26773000000)
-- USD, strict half-million interval. 2026Q2-release-Q-R, 2026Q2-release-Y-R, 2026Q2-release-Q-O, 2026Q2-release-Y-O, 2026Q2-release-Q-P, 2026Q2-release-Y-P, 2026Q2-release-Q-T, 2026Q2-release-Y-T, 2026Q2-release-Q-N, 2026Q2-release-Y-N, 2026Q2-filing-Q-R, 2026Q2-filing-Y-R, 2026Q2-filing-Q-O, 2026Q2-filing-Y-O, 2026Q2-filing-Q-P, 2026Q2-filing-Y-P, 2026Q2-filing-Q-T, 2026Q2-filing-Y-T, 2026Q2-filing-Q-N, 2026Q2-filing-Y-N
abbrev valid_2026Q2 (m : Series) : Prop :=
  m.s2026Q2QN = m.s2026Q2QP - m.s2026Q2QT ∧
  fits (m.s2026Q2QR) (60801000000) ∧
  fits (m.s2026Q1QR + m.s2026Q2QR) (117111000000) ∧
  fits (m.s2026Q2QO) (18775000000) ∧
  fits (m.s2026Q1QO + m.s2026Q2QO) (41647000000) ∧
  fits (m.s2026Q2QP) (18756000000) ∧
  fits (m.s2026Q1QP + m.s2026Q2QP) (40508000000) ∧
  fits (m.s2026Q2QT) (2908000000) ∧
  fits (m.s2026Q1QT + m.s2026Q2QT) (-2113000000) ∧
  fits (m.s2026Q2QN) (15848000000) ∧
  fits (m.s2026Q1QN + m.s2026Q2QN) (42621000000) ∧
  fits (m.s2026Q2QR) (60801000000) ∧
  fits (m.s2026Q1QR + m.s2026Q2QR) (117111000000) ∧
  fits (m.s2026Q2QO) (18775000000) ∧
  fits (m.s2026Q1QO + m.s2026Q2QO) (41647000000) ∧
  fits (m.s2026Q2QP) (18756000000) ∧
  fits (m.s2026Q1QP + m.s2026Q2QP) (40508000000) ∧
  fits (m.s2026Q2QT) (2908000000) ∧
  fits (m.s2026Q1QT + m.s2026Q2QT) (-2113000000) ∧
  fits (m.s2026Q2QN) (15848000000) ∧
  fits (m.s2026Q1QN + m.s2026Q2QN) (42621000000)
-- 2023Q1-release-Q-R, 2023Q1-release-Q-O, 2023Q1-release-Q-P, 2023Q1-release-Q-T, 2023Q1-release-Q-N, 2023Q1-filing-Q-R, 2023Q1-filing-Q-O, 2023Q1-filing-Q-P, 2023Q1-filing-Q-T, 2023Q1-filing-Q-N
theorem check_2023Q1 : valid_2023Q1 witness := by decide +kernel
#print axioms check_2023Q1
-- 2023Q2-release-Q-R, 2023Q2-release-Y-R, 2023Q2-release-Q-O, 2023Q2-release-Y-O, 2023Q2-release-Q-P, 2023Q2-release-Y-P, 2023Q2-release-Q-T, 2023Q2-release-Y-T, 2023Q2-release-Q-N, 2023Q2-release-Y-N, 2023Q2-filing-Q-R, 2023Q2-filing-Y-R, 2023Q2-filing-Q-O, 2023Q2-filing-Y-O, 2023Q2-filing-Q-P, 2023Q2-filing-Y-P, 2023Q2-filing-Q-T, 2023Q2-filing-Y-T, 2023Q2-filing-Q-N, 2023Q2-filing-Y-N
theorem check_2023Q2 : valid_2023Q2 witness := by decide +kernel
#print axioms check_2023Q2
-- 2023Q3-release-Q-R, 2023Q3-release-Y-R, 2023Q3-release-Q-O, 2023Q3-release-Y-O, 2023Q3-release-Q-P, 2023Q3-release-Y-P, 2023Q3-release-Q-T, 2023Q3-release-Y-T, 2023Q3-release-Q-N, 2023Q3-release-Y-N, 2023Q3-filing-Q-R, 2023Q3-filing-Y-R, 2023Q3-filing-Q-O, 2023Q3-filing-Y-O, 2023Q3-filing-Q-P, 2023Q3-filing-Y-P, 2023Q3-filing-Q-T, 2023Q3-filing-Y-T, 2023Q3-filing-Q-N, 2023Q3-filing-Y-N
theorem check_2023Q3 : valid_2023Q3 witness := by decide +kernel
#print axioms check_2023Q3
-- 2023Q4-release-Q-R, 2023Q4-release-Y-R, 2023Q4-release-Q-O, 2023Q4-release-Y-O, 2023Q4-release-Q-P, 2023Q4-release-Y-P, 2023Q4-release-Q-T, 2023Q4-release-Y-T, 2023Q4-release-Q-N, 2023Q4-release-Y-N, 2023Q4-filing-Y-R, 2023Q4-filing-Y-O, 2023Q4-filing-Y-P, 2023Q4-filing-Y-T, 2023Q4-filing-Y-N
theorem check_2023Q4 : valid_2023Q4 witness := by decide +kernel
#print axioms check_2023Q4
-- 2024Q1-release-Q-R, 2024Q1-release-Q-O, 2024Q1-release-Q-P, 2024Q1-release-Q-T, 2024Q1-release-Q-N, 2024Q1-filing-Q-R, 2024Q1-filing-Q-O, 2024Q1-filing-Q-P, 2024Q1-filing-Q-T, 2024Q1-filing-Q-N
theorem check_2024Q1 : valid_2024Q1 witness := by decide +kernel
#print axioms check_2024Q1
-- 2024Q2-release-Q-R, 2024Q2-release-Y-R, 2024Q2-release-Q-O, 2024Q2-release-Y-O, 2024Q2-release-Q-P, 2024Q2-release-Y-P, 2024Q2-release-Q-T, 2024Q2-release-Y-T, 2024Q2-release-Q-N, 2024Q2-release-Y-N, 2024Q2-filing-Q-R, 2024Q2-filing-Y-R, 2024Q2-filing-Q-O, 2024Q2-filing-Y-O, 2024Q2-filing-Q-P, 2024Q2-filing-Y-P, 2024Q2-filing-Q-T, 2024Q2-filing-Y-T, 2024Q2-filing-Q-N, 2024Q2-filing-Y-N
theorem check_2024Q2 : valid_2024Q2 witness := by decide +kernel
#print axioms check_2024Q2
-- 2024Q3-release-Q-R, 2024Q3-release-Y-R, 2024Q3-release-Q-O, 2024Q3-release-Y-O, 2024Q3-release-Q-P, 2024Q3-release-Y-P, 2024Q3-release-Q-T, 2024Q3-release-Y-T, 2024Q3-release-Q-N, 2024Q3-release-Y-N, 2024Q3-filing-Q-R, 2024Q3-filing-Y-R, 2024Q3-filing-Q-O, 2024Q3-filing-Y-O, 2024Q3-filing-Q-P, 2024Q3-filing-Y-P, 2024Q3-filing-Q-T, 2024Q3-filing-Y-T, 2024Q3-filing-Q-N, 2024Q3-filing-Y-N
theorem check_2024Q3 : valid_2024Q3 witness := by decide +kernel
#print axioms check_2024Q3
-- 2024Q4-release-Q-R, 2024Q4-release-Y-R, 2024Q4-release-Q-O, 2024Q4-release-Y-O, 2024Q4-release-Q-P, 2024Q4-release-Y-P, 2024Q4-release-Q-T, 2024Q4-release-Y-T, 2024Q4-release-Q-N, 2024Q4-release-Y-N, 2024Q4-filing-Y-R, 2024Q4-filing-Y-O, 2024Q4-filing-Y-P, 2024Q4-filing-Y-T, 2024Q4-filing-Y-N
theorem check_2024Q4 : valid_2024Q4 witness := by decide +kernel
#print axioms check_2024Q4
-- 2025Q1-release-Q-R, 2025Q1-release-Q-O, 2025Q1-release-Q-P, 2025Q1-release-Q-T, 2025Q1-release-Q-N, 2025Q1-filing-Q-R, 2025Q1-filing-Q-O, 2025Q1-filing-Q-P, 2025Q1-filing-Q-T, 2025Q1-filing-Q-N
theorem check_2025Q1 : valid_2025Q1 witness := by decide +kernel
#print axioms check_2025Q1
-- 2025Q2-release-Q-R, 2025Q2-release-Y-R, 2025Q2-release-Q-O, 2025Q2-release-Y-O, 2025Q2-release-Q-P, 2025Q2-release-Y-P, 2025Q2-release-Q-T, 2025Q2-release-Y-T, 2025Q2-release-Q-N, 2025Q2-release-Y-N, 2025Q2-filing-Q-R, 2025Q2-filing-Y-R, 2025Q2-filing-Q-O, 2025Q2-filing-Y-O, 2025Q2-filing-Q-P, 2025Q2-filing-Y-P, 2025Q2-filing-Q-T, 2025Q2-filing-Y-T, 2025Q2-filing-Q-N, 2025Q2-filing-Y-N
theorem check_2025Q2 : valid_2025Q2 witness := by decide +kernel
#print axioms check_2025Q2
-- 2025Q3-release-Q-R, 2025Q3-release-Y-R, 2025Q3-release-Q-O, 2025Q3-release-Y-O, 2025Q3-release-Q-P, 2025Q3-release-Y-P, 2025Q3-release-Q-T, 2025Q3-release-Y-T, 2025Q3-release-Q-N, 2025Q3-release-Y-N, 2025Q3-filing-Q-R, 2025Q3-filing-Y-R, 2025Q3-filing-Q-O, 2025Q3-filing-Y-O, 2025Q3-filing-Q-P, 2025Q3-filing-Y-P, 2025Q3-filing-Q-T, 2025Q3-filing-Y-T, 2025Q3-filing-Q-N, 2025Q3-filing-Y-N
theorem check_2025Q3 : valid_2025Q3 witness := by decide +kernel
#print axioms check_2025Q3
-- 2025Q4-release-Q-R, 2025Q4-release-Y-R, 2025Q4-release-Q-O, 2025Q4-release-Y-O, 2025Q4-release-Q-P, 2025Q4-release-Y-P, 2025Q4-release-Q-T, 2025Q4-release-Y-T, 2025Q4-release-Q-N, 2025Q4-release-Y-N, 2025Q4-filing-Y-R, 2025Q4-filing-Y-O, 2025Q4-filing-Y-P, 2025Q4-filing-Y-T, 2025Q4-filing-Y-N
theorem check_2025Q4 : valid_2025Q4 witness := by decide +kernel
#print axioms check_2025Q4
-- 2026Q1-release-Q-R, 2026Q1-release-Q-O, 2026Q1-release-Q-P, 2026Q1-release-Q-T, 2026Q1-release-Q-N, 2026Q1-filing-Q-R, 2026Q1-filing-Q-O, 2026Q1-filing-Q-P, 2026Q1-filing-Q-T, 2026Q1-filing-Q-N
theorem check_2026Q1 : valid_2026Q1 witness := by decide +kernel
#print axioms check_2026Q1
-- 2026Q2-release-Q-R, 2026Q2-release-Y-R, 2026Q2-release-Q-O, 2026Q2-release-Y-O, 2026Q2-release-Q-P, 2026Q2-release-Y-P, 2026Q2-release-Q-T, 2026Q2-release-Y-T, 2026Q2-release-Q-N, 2026Q2-release-Y-N, 2026Q2-filing-Q-R, 2026Q2-filing-Y-R, 2026Q2-filing-Q-O, 2026Q2-filing-Y-O, 2026Q2-filing-Q-P, 2026Q2-filing-Y-P, 2026Q2-filing-Q-T, 2026Q2-filing-Y-T, 2026Q2-filing-Q-N, 2026Q2-filing-Y-N
theorem check_2026Q2 : valid_2026Q2 witness := by decide +kernel
#print axioms check_2026Q2
-- holdout.json
theorem simultaneous : ∃ m : Series, valid_2023Q1 m ∧ valid_2023Q2 m ∧ valid_2023Q3 m ∧ valid_2023Q4 m ∧ valid_2024Q1 m ∧ valid_2024Q2 m ∧ valid_2024Q3 m ∧ valid_2024Q4 m ∧ valid_2025Q1 m ∧ valid_2025Q2 m ∧ valid_2025Q3 m ∧ valid_2025Q4 m ∧ valid_2026Q1 m ∧ valid_2026Q2 m := ⟨witness, check_2023Q1, check_2023Q2, check_2023Q3, check_2023Q4, check_2024Q1, check_2024Q2, check_2024Q3, check_2024Q4, check_2025Q1, check_2025Q2, check_2025Q3, check_2025Q4, check_2026Q1, check_2026Q2⟩
#print axioms simultaneous
-- w_exchange p2 l6, w_exchange p2 l7, w_exchange p2 l8, w_exchange p2 l9, w_exchange p2 l10, w_exchange p2 l11, w_exchange p2 l12, w_exchange p2 l13, w_exchange p2 l14, w_exchange p2 l15
theorem revisions_1 : (11819297329 : Int) + (338068623567) = 349887920896 ∧ (17546298702210 : Int) + (338068623567) = 17884367325777 ∧ (307569027437 : Int) + (108911808913) = 416480836350 ∧ (2251717350791 : Int) + (108911808913) = 2360629159704 ∧ (19798016053001 : Int) + (446980432480) = 20244996485481 ∧ (816759111497 : Int) + (-248463508454) = 568295603043 ∧ (1152961878211 : Int) + (-91350000000) = 1061611878211 ∧ (50408333104 : Int) + (1858919893039) = 1909328226143 ∧ (4549214414071 : Int) + (1519106384585) = 6068320798656 ∧ (4621740254095 : Int) + (1519106384585) = 6140846638680 := by decide +kernel
#print axioms revisions_1
-- w_exchange p2 l16, w_exchange p2 l19, w_exchange p2 l20, w_exchange p2 l21, w_exchange p2 l22, w_exchange p2 l26, w_exchange p2 l27, w_exchange p2 l28, w_exchange p2 l29, w_exchange p2 l30
theorem revisions_2 : (10251702567687 : Int) + (-1044395270407) = 9207307297280 ∧ (14814554776845 : Int) + (-1044395270407) = 13770159506438 ∧ (361721022061 : Int) + (-27730681698) = 333990340363 ∧ (15176275798906 : Int) + (-1072125952105) = 14104149846801 ∧ (19798016053001 : Int) + (446980432480) = 20244996485481 ∧ (3694035611635 : Int) + (-1985459045840) = 1708576565795 ∧ (3694035611635 : Int) + (-1985459045840) = 1708576565795 ∧ (1652260112812 : Int) + (-555957776368) = 1096302336444 ∧ (822204354633 : Int) + (-464607776368) = 357596578265 ∧ (240773886187 : Int) + (-91350000000) = 149423886187 := by decide +kernel
#print axioms revisions_2
-- w_exchange p2 l33, w_exchange p2 l36, w_exchange p2 l37, w_exchange p2 l40, w_exchange p2 l43, w_exchange p2 l46, w_exchange p2 l47, w_exchange p3 l2, w_exchange p3 l5, w_exchange p3 l8
theorem revisions_3 : (2044593769484 : Int) + (-1429501269472) = 615092500012 ∧ (2043099138320 : Int) + (-1429501269472) = 613597868848 ∧ (506302712683 : Int) + (-357375317367) = 148927395316 ∧ (1536796425637 : Int) + (-1072125952105) = 464670473532 ∧ (1536796425637 : Int) + (-1072125952105) = 464670473532 ∧ (1486026575248 : Int) + (-1044395270407) = 441631304841 ∧ (50769850389 : Int) + (-27730681698) = 23039168691 ∧ (1536796425637 : Int) + (-1072125952105) = 464670473532 ∧ (1486026575248 : Int) + (-1044395270407) = 441631304841 ∧ (50769850389 : Int) + (-27730681698) = 23039168691 := by decide +kernel
#print axioms revisions_3
-- w_exchange p3 l15, w_exchange p3 l16, w_exchange p3 l17, w_exchange p3 l18, w_exchange p3 l19, w_exchange p3 l20, w_exchange p3 l21, w_exchange p3 l22, w_exchange p3 l23, w_exchange p3 l24
theorem revisions_4 : (19140728930 : Int) + (799515947116) = 818656676046 ∧ (17050430317734 : Int) + (799515947116) = 17849946264850 ∧ (314996543377 : Int) + (157020730982) = 472017274359 ∧ (2291107938537 : Int) + (157020730982) = 2448128669519 ∧ (19341538256271 : Int) + (956536678098) = 20298074934369 ∧ (453986275452 : Int) + (-60873118101) = 393113157351 ∧ (1890534685109 : Int) + (-189667068440) = 1700867616669 ∧ (42299632165 : Int) + (2732562447430) = 2774862079595 ∧ (4867725936720 : Int) + (2482022260889) = 7349748197609 ∧ (4928424465468 : Int) + (2482022260889) = 7410446726357 := by decide +kernel
#print axioms revisions_4
-- w_exchange p3 l25, w_exchange p3 l26, w_exchange p3 l27, w_exchange p3 l28, w_exchange p3 l29, w_exchange p3 l33, w_exchange p3 l34, w_exchange p3 l35, w_exchange p3 l36, w_exchange p3 l37
theorem revisions_5 : (9484788655507 : Int) + (-1486809168340) = 7997979487167 ∧ (14047640864665 : Int) + (-1486809168340) = 12560831696325 ∧ (365472926138 : Int) + (-38676414451) = 326796511687 ∧ (14413113790803 : Int) + (-1525485582791) = 12887628208012 ∧ (19341538256271 : Int) + (956536678098) = 20298074934369 ∧ (5277098438352 : Int) + (-2926101233487) = 2350997204865 ∧ (5277098438352 : Int) + (-2926101233487) = 2350997204865 ∧ (2613715844011 : Int) + (-892120456433) = 1721595387578 ∧ (1222818991158 : Int) + (-702453387993) = 520365603165 ∧ (539639399235 : Int) + (-189667068440) = 349972330795 := by decide +kernel
#print axioms revisions_5
-- w_exchange p3 l38, w_exchange p3 l41, w_exchange p3 l42, w_exchange p3 l43, w_exchange p3 l44, w_exchange p4 l5, w_exchange p4 l6, w_exchange p4 l7, w_exchange p4 l10, w_exchange p4 l11
theorem revisions_6 : (2674589409187 : Int) + (-2033980777054) = 640608632133 ∧ (2671880639993 : Int) + (-2033980777054) = 637899862939 ∧ (658364645674 : Int) + (-508495194263) = 149869451411 ∧ (2013515994319 : Int) + (-1525485582791) = 488030411528 ∧ (2013515994319 : Int) + (-1525485582791) = 488030411528 ∧ (1949194239853 : Int) + (-1486809168340) = 462385071513 ∧ (64321754466 : Int) + (-38676414451) = 25645340015 ∧ (2013515994319 : Int) + (-1525485582791) = 488030411528 ∧ (1949194239853 : Int) + (-1486809168340) = 462385071513 ∧ (64321754466 : Int) + (-38676414451) = 25645340015 := by decide +kernel
#print axioms revisions_6
-- w_exchange p4 l18, w_exchange p4 l19, w_exchange p4 l20, w_exchange p4 l21, w_exchange p4 l22, w_exchange p4 l23, w_exchange p4 l24, w_exchange p4 l25, w_exchange p4 l26, w_exchange p4 l27
theorem revisions_7 : (14406708688 : Int) + (840286777193) = 854693485881 ∧ (15772423782582 : Int) + (840286777193) = 16612710559775 ∧ (319629844885 : Int) + (170501707522) = 490131552407 ∧ (2334918537695 : Int) + (170501707522) = 2505420245217 ∧ (18107342320277 : Int) + (1010788484715) = 19118130804992 ∧ (155631178578 : Int) + (-1206615587) = 154424562991 ∧ (934603940935 : Int) + (-189667068440) = 744936872495 ∧ (38575460264 : Int) + (2744150257602) = 2782725717866 ∧ (3437316380918 : Int) + (2553276573575) = 5990592954493 ∧ (3487293699566 : Int) + (2553276573575) = 6040570273141 := by decide +kernel
#print axioms revisions_7
-- w_exchange p4 l28, w_exchange p4 l29, w_exchange p4 l30, w_exchange p4 l31, w_exchange p4 l32, w_exchange p4 l36, w_exchange p4 l37, w_exchange p4 l38, w_exchange p4 l39, w_exchange p4 l40
theorem revisions_8 : (9686722070683 : Int) + (-1503672475811) = 8183049594872 ∧ (14249574279841 : Int) + (-1503672475811) = 12745901804030 ∧ (370474340870 : Int) + (-38815613049) = 331658727821 ∧ (14620048620711 : Int) + (-1542488088860) = 13077560531851 ∧ (18107342320277 : Int) + (1010788484715) = 19118130804992 ∧ (6094532108357 : Int) + (-3030759342860) = 3063772765497 ∧ (6094532108357 : Int) + (-3030759342860) = 3063772765497 ∧ (3161221831125 : Int) + (-974108557714) = 2187113273411 ∧ (1528172478658 : Int) + (-784441489274) = 743730989384 ∧ (663001516578 : Int) + (-189667068440) = 473334448138 := by decide +kernel
#print axioms revisions_8
-- w_exchange p4 l41, w_exchange p4 l44, w_exchange p5 l2, w_exchange p5 l3, w_exchange p5 l6, w_exchange p5 l9, w_exchange p5 l10, w_exchange p5 l11, w_exchange p5 l14, w_exchange p5 l15
theorem revisions_9 : (2947479780864 : Int) + (-2056650785146) = 890828995718 ∧ (2943616350549 : Int) + (-2056650785146) = 886965565403 ∧ (722430956672 : Int) + (-514162696286) = 208268260386 ∧ (2221185393877 : Int) + (-1542488088860) = 678697305017 ∧ (2221185393877 : Int) + (-1542488088860) = 678697305017 ∧ (2151127655029 : Int) + (-1503672475811) = 647455179218 ∧ (70057738848 : Int) + (-38815613049) = 31242125799 ∧ (2221185393877 : Int) + (-1542488088860) = 678697305017 ∧ (2151127655029 : Int) + (-1503672475811) = 647455179218 ∧ (70057738848 : Int) + (-38815613049) = 31242125799 := by decide +kernel
#print axioms revisions_9
-- w_old, w_new, w_exchange, w_annual
theorem annual_R : (5277098438352 : Int) + (-2926101233487) = 2350997204865 ∧ (1708576565795 : Int) + 642420639070 = 2350997204865 ∧ (1708576565795 + 642420639070 + 712775560632 + 989078211526 : Int) = 4052850977023 := by decide +kernel
#print axioms annual_R
-- w_old, w_new, w_exchange, w_annual
theorem annual_N : (1949194239853 : Int) + (-1486809168340) = 462385071513 ∧ (441631304841 : Int) + 20753766672 = 462385071513 ∧ (441631304841 + 20753766672 + 185070107705 + 247970541033 : Int) = 895425720251 := by decide +kernel
#print axioms annual_N
-- q3_original p1, q3_revised p1
theorem q3_standalone : (201933415176 : Int) - 185070107705 = 16863307471 ∧ (16500000000 : Int) < 16863307471 ∧ (16863307471 : Int) < 17500000000 := by decide +kernel
#print axioms q3_standalone
-- w_exchange, expert.htm
theorem q3_residual : ((1503672475811 + 500000000 : Nat) / 1000000000) - ((1044395270407 + 500000000 : Nat) / 1000000000) - ((442413897933 + 500000000 : Nat) / 1000000000) = 18 ∧ ((16863307471 + 500000000 : Nat) / 1000000000) = 17 := by decide +kernel
#print axioms q3_residual
-- mt_2025 p3, mt25 p47, legacy B29
theorem capital : (1256197800 : Int) - 3927585 = 1252270215 ∧ (1256200000 : Int) - 1256197800 < 50000 ∧ (1256200000 : Int) - 1252270215 > 50000 := by decide +kernel
#print axioms capital
-- cash.json, fii p1, fiber p1
theorem cash_interval : (433000000 : Rat) < (425489530057175 / 981714 : Rat) ∧ (425489530057175 / 981714 : Rat) < (433500000 / 1 : Rat) ∧ (433500000 / 1 : Rat) ≤ 433500000 ∧ (-12393617009 / 50 : Rat) + (111118625259 / 100 : Rat) + (425489530057175 / 981714 : Rat) * (1 - 8/10000) = (509478179600 / 393 : Rat) ∧ (-12393617009 / 50 : Rat) + (111118625259 / 100 : Rat) + (433500000 / 1 : Rat) * (1 - 8/10000) ≤ (1296500000 / 1 : Rat) := by decide +kernel
#print axioms cash_interval
end Shared
