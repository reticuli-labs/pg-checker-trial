import Mathlib

/-- Every prime that leaves 1 on division by 4 is a sum of two squares (Fermat). -/
abbrev Heavy.two_squares.Statement : Prop :=
  ∀ p : ℕ, p.Prime → p % 4 = 1 → ∃ a b : ℕ, a ^ 2 + b ^ 2 = p
