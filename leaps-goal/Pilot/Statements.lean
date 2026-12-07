module

public import LeapsInBounds.Statements.SquarePacking

/-!
A probe, not a goal. The judge asks each problem for a statement that has a name. This file gives one name to one
bound, stated in the registry's own definition, which the runner copies in beside it unchanged
(`LeapsInBounds/Statements/SquarePacking.lean`, from github.com/daniel-munro/leaps-in-bounds, MIT licence).

It is written in Lean's module style, as the registry's files are, so that an answer in either style can import it.
-/

@[expose] public section

/-- `s(5) ≥ √5`: five unit squares do not fit in a square of side less than `√5`. The area bound. -/
def Pilot.Lower5 : Prop := LeapsInBounds.SquarePacking.SqrtLowerBound 5 5
