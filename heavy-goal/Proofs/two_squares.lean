import Heavy.Statements.two_squares

theorem Heavy.two_squares : Heavy.two_squares.Statement := by
  intro p hp h
  haveI : Fact p.Prime := ⟨hp⟩
  exact Nat.Prime.sq_add_sq (by omega)
