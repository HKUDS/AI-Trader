import UsLaw.Kernel.Basic

/-!
# The index of a title's sections, checked against the structure

A proof that a cited section does not exist cannot search a whole title (some have more than 20,000 sections), so it
searches the sections that share the cited number's key: its part in the CFR (52 for 52.21), its leading digits in the
Code (1395 for 1395ww). The index that groups the numbers by key is not trusted: each structure file carries its part
of the index, and the kernel checks, when the file is built, that the part lists exactly the file's sections, in
order, each under its own key (`Group.indexes`). The title's index joins the parts, and the kernel checks that they
follow one another from the title's first section to its last with no file left out, the keys ascending
(`Index.ok`). An index that leaves out, adds or moves a section number does not build.
-/

namespace UsLaw

/-- The key a section number is filed under: in the CFR the characters before the point (its part), in the Code its
leading digits. -/
def keyOf (cfr : Bool) (n : String) : List Char :=
  if cfr then n.toList.takeWhile (· != '.') else n.toList.takeWhile Char.isDigit

/-- Strictly ascending, in the order of characters. -/
def ascending : List (List Char) → Bool
  | a :: b :: t => decide (a < b) && ascending (b :: t)
  | _ => true

/-- The section numbers that share one key, in order. -/
structure Group where
  key : String
  nums : List String
  deriving Repr, Inhabited

/-- `groups` index exactly the sections `secs`, in order: the keys ascend, every number is under its own key, and the
numbers, with the title's prefix, are the sections' identifiers one for one. -/
def Group.indexes (cfr : Bool) (pfx : String) (groups : List Group) (secs : List Sec) : Bool :=
  ascending (groups.map (·.key.toList)) &&
  groups.all (fun g => g.nums.all (fun n => keyOf cfr n == g.key.toList)) &&
  (groups.flatMap (fun g => g.nums.map (pfx ++ ·)) == secs.map Sec.id)

/-- The index of one structure file: its sections, the identifiers of the last section of the file before it and of
the first section of the file after it ("" at either end of the title), and its groups, checked when the file is
built. -/
structure IndexPart where
  cfr : Bool
  pfx : String
  prev : String
  next : String
  secs : List Sec
  groups : List Group
  ok : Group.indexes cfr pfx groups secs = true

namespace IndexPart
def firstId (p : IndexPart) : String := (p.secs.head?.map Sec.id).getD ""
def lastId (p : IndexPart) : String := (p.secs.getLast?.map Sec.id).getD ""
def firstKey (p : IndexPart) : List Char := (p.groups.head?.map (·.key.toList)).getD []
def lastKey (p : IndexPart) : List Char := (p.groups.getLast?.map (·.key.toList)).getD []
end IndexPart

/-- The parts follow one another with no file left out (each names its neighbours' boundary sections), the last
ends the title, and the keys do not go down from one part to the next. -/
def chained : List IndexPart → Bool
  | a :: b :: t => a.next == b.firstId && b.prev == a.lastId && !decide (b.firstKey < a.lastKey) && chained (b :: t)
  | [a] => a.next == ""
  | [] => false

/-- A title's index: its structure files' parts, from the first (which begins the title) to the last. -/
structure Index where
  cfr : Bool
  pfx : String
  parts : List IndexPart
  ok : (parts.all (fun p => p.cfr == cfr && p.pfx == pfx) && (parts.head?.map (·.prev == "")).getD false &&
        chained parts) = true

/-- `num` is not the number of a section of the title. Every section under its key lies in the `n` parts from part
`i`: the part before them ends below the key and the part after them begins above it, the keys ascending through the
title; and no group of those parts with that key holds `num`. -/
def Index.lacks (x : Index) (num : String) (i n : Nat) : Bool :=
  let k := keyOf x.cfr num
  (i == 0 || (x.parts[i - 1]?.map (fun p => decide (p.lastKey < k))).getD false) &&
  (x.parts[i + n]?.map (fun p => decide (k < p.firstKey))).getD true &&
  ((x.parts.drop i).take n).all
    (fun p => p.groups.all (fun g => g.key.toList != k || !g.nums.contains num))

end UsLaw
