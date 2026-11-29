import Bridge.Statements
open LeapsInBounds

theorem Bridge.length_step : Bridge.length_step.Statement := by
  intro c l
  unfold Sorting.step
  split <;> simp
