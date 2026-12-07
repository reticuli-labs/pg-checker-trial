import Heavy.Statements.quadratic_reciprocity

theorem Heavy.quadratic_reciprocity : Heavy.quadratic_reciprocity.Statement := by
  intro p q _ _ hp hq hpq
  exact legendreSym.quadratic_reciprocity hp hq hpq
