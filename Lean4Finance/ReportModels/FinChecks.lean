module
public import ResearchCore.FinRefinement
public import ReportModels.FinPrograms
@[expose] public section
set_option autoImplicit false
namespace ReportModels.FinChecks
open ResearchCore.FinDSL ReportModels.FinPrograms

/-- The original support calculus receives positive evidence only. Negative and
    missing evidence remain distinct in evaluate. Atomic text facts are held fixed. -/
def closed (s : Nat → Status) (n : Nat) : Status :=
  if n < 22 then .supported else s n

def project (s : Nat → Status) : ReportModels.NovemberSupport.Support :=
  ⟨s 22 = .supported,s 23 = .supported,s 24 = .supported,s 25 = .supported,
   s 26 = .supported,s 27 = .supported,s 28 = .supported,s 29 = .supported,
   s 30 = .supported,s 31 = .supported,s 32 = .supported,s 33 = .supported,
   s 34 = .supported,s 35 = .supported,s 36 = .supported,s 37 = .supported,
   s 38 = .supported,s 39 = .supported⟩

theorem nov_buy_refines (s : Nat → Status) :
    evaluate (closed s) NovemberPE_buy = .supported ↔ ReportModels.NovemberSupport.buy (project s) := by
  rw [positive]
  simp [NovemberPE_buy,supports,closed,project,ReportModels.NovemberSupport.buy,
    ReportModels.NovemberSupport.operatingBuy,ReportModels.NovemberSupport.cy,
    ReportModels.NovemberSupport.profit,ReportModels.NovemberSupport.sales,
    ReportModels.NovemberSupport.delivery,ReportModels.NovemberSupport.orders,
    ReportModels.NovemberSupport.supplyGate,ReportModels.NovemberSupport.channel]

theorem pricing_roundtrip (s : Nat → Status) :
    evaluate (closed s) NovemberPE_sustainPE = s 37 := by
  simp [closed,NovemberPE_sustainPE,evaluate]

theorem pricing_reachable (s : Nat → Status) :
    evaluate (closed s) NovemberPE_sustainPE = .supported ↔
      ReportModels.NovemberSupport.sustainPE (project s) := by
  rw [pricing_roundtrip]; rfl

theorem no_source_only_buy :
    evaluate (closed (fun _ => .unknown)) NovemberPE_buy = .unknown := by decide +kernel

theorem unavailable_on_title (p : ResearchCore.Thesis.Point) :
    run 20261118 (NovemberPE p) = none := late_rejected _ _ (by simp [NovemberPE])

theorem locked_pe (p : ResearchCore.Thesis.Point) :
    (NovemberPE_locked p).model = ReportModels.Thesis.NovemberPE.make {p with x5:=13} := by rfl

theorem locked_pb (p : ResearchCore.Thesis.Point) :
    (MayBook_locked p).model = ReportModels.Thesis.MayBook.make {p with x6:=20} := by rfl

theorem no_phillip_transfer (p : ResearchCore.Thesis.Point) (t : ℚ) :
    judge (Guidance p).policy t = .unknown ∧ judge (Blackwell p).policy t = .unknown ∧
    judge (Inventory p).policy t = .unknown ∧ judge (RollForward p).policy t = .unknown :=
  ⟨rfl,rfl,rfl,rfl⟩

theorem single_threshold_correct (m : ResearchCore.FinDSL.Mandate) (price : ℚ)
    (hq : 0 < m.quote) (hd : 0 ≤ m.dividend) (hu : m.ceiling = none) :
    judge (some m) price = .supported ↔ qualifies m price := by
  rw [← rate_iff _ _ hq]
  simp [judge,not_le.mpr hq,not_lt.mpr hd,hu]

end ReportModels.FinChecks
