import Mathlib

/-- Addition of natural numbers is commutative. The floor of the ladder: Lean's core alone. -/
abbrev Heavy.add_comm.Statement : Prop :=
  ∀ a b : ℕ, a + b = b + a
