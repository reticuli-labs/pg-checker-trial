import Bridge.Statements
open LeapsInBounds

theorem Bridge.step_agrees : Bridge.step_agrees.Statement := by
  intro c l h12 h2 k
  have h1 : c.1 < l.length := by omega
  have hmin : min c.1 c.2 = c.1 := by omega
  have hmax : max c.1 c.2 = c.2 := by omega
  simp only [Sorting.step, SortingNetwork.applyComparator, hmin, hmax, h1, h2, and_self, ite_true]
  simp only [List.getD_eq_getElem?_getD, List.getElem?_set, List.length_set]
  by_cases hk1 : k = c.1
  · subst hk1
    have hne : ¬ c.2 = c.1 := by omega
    simp [h1, hne]
  · by_cases hk2 : k = c.2
    · subst hk2
      simp [h2, hk1]
    · have a : ¬ c.2 = k := fun h => hk2 h.symm
      have b : ¬ c.1 = k := fun h => hk1 h.symm
      simp [a, b, hk1, hk2]
