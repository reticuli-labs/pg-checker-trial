import Bridge.Statements
import Proofs.length_step
open LeapsInBounds

theorem Bridge.length_run : Bridge.length_run.Statement := by
  intro net
  induction net with
  | nil => intro l; rfl
  | cons c net ih =>
    intro l
    have := ih (Sorting.step c l)
    simp only [Sorting.run, List.foldl_cons] at this ⊢
    rw [this, Bridge.length_step]
