import Bridge.Statements

open LeapsInBounds

theorem Bridge.step_agrees : Bridge.step_agrees.Statement := by
  intro c l hlt bound k
  have fstBound := Nat.lt_trans hlt bound
  simp only [Sorting.step, SortingNetwork.applyComparator, Nat.min_eq_left hlt.le,
    Nat.max_eq_right hlt.le, fstBound, bound, and_self, ite_true, List.getD_eq_getElem?_getD,
    List.getElem?_set, List.length_set]
  rcases eq_or_ne k c.1 with rfl | hk
  · simp [hlt.ne', fstBound]
  · rcases eq_or_ne k c.2 with rfl | hk'
    · simp [bound, hk]
    · simp [hk, hk', Ne.symm hk, Ne.symm hk']
