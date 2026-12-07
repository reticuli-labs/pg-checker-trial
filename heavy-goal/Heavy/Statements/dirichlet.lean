import Mathlib

/-- Every residue class of units modulo q holds infinitely many primes (Dirichlet's theorem). -/
abbrev Heavy.dirichlet.Statement : Prop :=
  ∀ (q : ℕ) [NeZero q] (a : ZMod q), IsUnit a → {p : ℕ | p.Prime ∧ (p : ZMod q) = a}.Infinite
