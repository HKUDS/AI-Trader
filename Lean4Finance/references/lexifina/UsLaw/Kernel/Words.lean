/-!
# Words: what the printed text shows

The structure of the CFR (`Sec`) is read off the official text by a parser that places each paragraph by its
designation; where the text runs one paragraph into another, or prints a designation oddly, that placing can be wrong.
A fault about CFR numbering is therefore proved against the words themselves: the fault quotes the words, as
characters, one line a paragraph, and the kernel reads them here character by character.

`printsDesig d line` is generous: it holds when `line` prints `(d)` anywhere, or begins with `d)` or `(d ` (a parenthesis
left out); a designation proved not printed is not printed in any of these forms. For a designation said to be skipped,
`printsLoose` adds " d)", "(d " and the case misprinted ("(C)" for "(c)") anywhere in a line.

The functions are written with the list recursor directly: the kernel then reduces them a step at a time, about twice
as fast over a long text as through the auxiliary structure that structural recursion builds. They are not compiled
(`noncomputable`); only the kernel runs them.
-/

namespace UsLaw

/-- `p` begins `l`. -/
noncomputable def leads (p : List Char) : List Char → Bool :=
  List.rec (motive := fun _ => List Char → Bool) (fun _ => true)
    (fun x _ ih l => List.casesOn (motive := fun _ => Bool) l false (fun c cs => x == c && ih cs)) p

/-- `p` occurs in `l`. -/
noncomputable def occurs (p l : List Char) : Bool :=
  List.rec (motive := fun _ => Bool) p.isEmpty (fun c cs ih => leads p (c :: cs) || ih) l

/-- The designations of a path, as characters: "b/1/iv" ↦ [['b'], ['1'], ['i', 'v']] ("" ↦ []). -/
def segsAux : List Char → List Char → List (List Char)
  | [], acc => [acc.reverse]
  | c :: cs, acc => if c = '/' then acc.reverse :: segsAux cs [] else segsAux cs (c :: acc)

def segs (path : String) : List (List Char) := if path == "" then [] else segsAux path.toList []

/-- The last designation of a path: "b/1/iv" ↦ ['i', 'v']. -/
def lastSeg (path : String) : List Char := (segs path).getLast?.getD []

/-- `sc` is `p` or one of the subdivisions above it ("" is the section). -/
def within (sc p : String) : Bool := (segs sc).isPrefixOf (segs p)

def swapCase (c : Char) : Char := if c.isLower then c.toUpper else if c.isUpper then c.toLower else c

/-- `line` prints designation `d`: "(d)" anywhere in it, or at its start "d)" or "(d " (a parenthesis left out). -/
noncomputable def printsDesig (d line : List Char) : Bool :=
  occurs ('(' :: (d ++ [')'])) line || leads (d ++ [')']) line || leads ('(' :: (d ++ [' '])) line

/-- Looser, for a designation said to be skipped: as `printsDesig`, or anywhere in the line " d)", "(d " or "(D)" (a
parenthesis left out, the case misprinted, in a paragraph run into the one before). -/
noncomputable def printsLoose (d line : List Char) : Bool :=
  printsDesig d line || occurs (' ' :: (d ++ [')'])) line || occurs ('(' :: (d ++ [' '])) line
    || occurs ('(' :: (d.map swapCase ++ [')'])) line

/-- `line` says the subdivision is reserved or removed. -/
noncomputable def saysReserved (line : List Char) : Bool :=
  occurs ['R', 'e', 's', 'e', 'r', 'v', 'e', 'd'] line || occurs ['R', 'e', 'm', 'o', 'v', 'e', 'd'] line

end UsLaw
