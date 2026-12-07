import Mathlib

/-- Between a positive number and its double there is a prime (Bertrand's postulate). -/
abbrev Heavy.bertrand.Statement : Prop :=
  ∀ n : ℕ, n ≠ 0 → ∃ p, Nat.Prime p ∧ n < p ∧ p ≤ 2 * n
