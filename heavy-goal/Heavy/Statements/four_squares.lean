import Mathlib

/-- Every natural number is a sum of four squares (Lagrange). -/
abbrev Heavy.four_squares.Statement : Prop :=
  ∀ n : ℕ, ∃ a b c d : ℕ, a ^ 2 + b ^ 2 + c ^ 2 + d ^ 2 = n
