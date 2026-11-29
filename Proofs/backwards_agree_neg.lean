import Bridge.Statements
open LeapsInBounds

theorem Bridge.backwards_agree_neg : ¬ Bridge.backwards_agree.Statement := by
  intro h
  have hnet : SortingNetwork.IsNetwork 2 [(1, 0)] := by
    intro c hc
    simp at hc
    subst hc
    decide
  have hthe : SortingNetwork.Sorts 2 [(1, 0)] := by
    intro v i j hij hj
    simp only [SortingNetwork.run, List.foldl_cons, List.foldl_nil, SortingNetwork.applyComparator]
    have hi : i = 0 ∨ i = 1 := by omega
    have hj' : j = 0 ∨ j = 1 := by omega
    rcases hi with rfl | rfl <;> rcases hj' with rfl | rfl <;> simp <;> omega
  have hmine := (h 2 [(1, 0)] hnet).mpr hthe [3, 5] rfl
  revert hmine
  decide
