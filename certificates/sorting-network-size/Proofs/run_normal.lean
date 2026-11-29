import Bridge.Statements
import Proofs.normal_form

open LeapsInBounds.SortingNetwork

theorem Bridge.run_normal : Bridge.run_normal.Statement := by
  intro net
  induction net with
  | nil => intro v; rfl
  | cons c cs ih =>
    intro v
    simp only [List.map_cons, run, List.foldl_cons, Bridge.normal_form]
    exact ih (applyComparator v c)
