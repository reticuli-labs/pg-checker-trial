import Bridge.Statements
import Proofs.length_step

theorem Bridge.length_run : Bridge.length_run.Statement := by
  intro net
  induction net with
  | nil => intro l; rfl
  | cons c cs ih =>
    intro l
    exact (ih (Sorting.step c l)).trans (Bridge.length_step c l)
