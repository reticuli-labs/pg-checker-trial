import Heavy.Statements.dirichlet

theorem Heavy.dirichlet : Heavy.dirichlet.Statement := by
  intro q _ a ha
  exact Nat.infinite_setOf_prime_and_eq_mod ha
