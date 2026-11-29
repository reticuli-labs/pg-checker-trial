import Bridge.Statements
import Proofs.length_step
import Proofs.step_agrees

open LeapsInBounds

theorem Bridge.run_agrees : Bridge.run_agrees.Statement := by
  intro net
  induction net with
  | nil => intro l _ k; rfl
  | cons c cs ih =>
    intro l valid k
    obtain ⟨ordered, bounded⟩ := valid c (by simp)
    have tailOk : ∀ d ∈ cs, d.1 < d.2 ∧ d.2 < (Sorting.step c l).length := by
      rw [Bridge.length_step]
      intro d hd
      exact valid d (List.mem_cons_of_mem c hd)
    have agree := funext (Bridge.step_agrees c l ordered bounded)
    simpa only [Sorting.run, SortingNetwork.run, List.foldl_cons, agree] using ih (Sorting.step c l) tailOk k
