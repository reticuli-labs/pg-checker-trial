import Mathlib

/-- The law of quadratic reciprocity for two different odd primes. -/
abbrev Heavy.quadratic_reciprocity.Statement : Prop :=
  ∀ (p q : ℕ) [Fact p.Prime] [Fact q.Prime], p ≠ 2 → q ≠ 2 → p ≠ q →
    legendreSym q p * legendreSym p q = (-1) ^ (p / 2 * (q / 2))
