import Bridge.Statements

theorem Bridge.normal_form : Bridge.normal_form.Statement := by
  intro v c
  obtain ⟨i, j⟩ := c
  have h : min i j ≤ max i j := (Nat.min_le_left i j).trans (Nat.le_max_left i j)
  simp [LeapsInBounds.SortingNetwork.applyComparator, Nat.min_eq_left h, Nat.max_eq_right h]
