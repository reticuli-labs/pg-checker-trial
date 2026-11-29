import Bridge.Statements
import Proofs.normal_form
open LeapsInBounds

theorem Bridge.run_normal : Bridge.run_normal.Statement := by
  intro net
  induction net with
  | nil => intro v; rfl
  | cons c net ih =>
    intro v
    simp only [SortingNetwork.run, List.map_cons, List.foldl_cons] at ih ⊢
    rw [Bridge.normal_form v c]; exact ih _
