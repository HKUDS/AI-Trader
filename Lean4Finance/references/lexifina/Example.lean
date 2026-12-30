import UsLaw.Kernel.Norm
import UsLaw.Kernel.Fault

open UsLaw
namespace ReferenceCheck

def sampleSection : Sec := ⟨"example", .inForce, [("a", .inForce)]⟩
def validLoc : Loc := ⟨sampleSection, "a", some 0⟩
def missingLoc : Loc := ⟨sampleSection, "b", some 0⟩

theorem valid_reference : (Ref.mk validLoc validLoc).ok = true := by decide
theorem missing_reference_rejected : (Ref.mk validLoc missingLoc).ok = false := by decide

theorem reading_record_passes_record_check :
    Evidence.check "" (.reading "nonempty quotation" "unverified interpretation") = true := by decide

theorem reading_record_is_not_a_proof :
    (Evidence.reading "nonempty quotation" "unverified interpretation").proves = false := by decide

#print axioms Ref.ok_sound
#print axioms valid_reference
#print axioms missing_reference_rejected
#print axioms reading_record_passes_record_check
#print axioms reading_record_is_not_a_proof

end ReferenceCheck
