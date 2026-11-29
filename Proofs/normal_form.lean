import Bridge.Statements
open LeapsInBounds

theorem Bridge.normal_form : Bridge.normal_form.Statement := by
  intro v c
  have h1 : min (min c.1 c.2) (max c.1 c.2) = min c.1 c.2 := by omega
  have h2 : max (min c.1 c.2) (max c.1 c.2) = max c.1 c.2 := by omega
  simp only [SortingNetwork.applyComparator, h1, h2]
