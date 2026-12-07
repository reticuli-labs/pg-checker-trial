import Mathlib

/-- The sum of the reciprocals of the squares is pi squared over six (the Basel problem). -/
abbrev Heavy.basel.Statement : Prop :=
  HasSum (fun n : ℕ => (1 : ℝ) / (n : ℝ) ^ 2) (Real.pi ^ 2 / 6)
