import Bridge.Statements
import Proofs.step_agrees
import Proofs.length_step
open LeapsInBounds

theorem Bridge.run_agrees : Bridge.run_agrees.Statement := by
  intro net
  induction net with
  | nil => intro l _ k; rfl
  | cons c net ih =>
    intro l h k
    have hc := h c (List.mem_cons_self ..)
    have hrest : ∀ d ∈ net, d.1 < d.2 ∧ d.2 < (Sorting.step c l).length := by
      intro d hd; rw [Bridge.length_step]; exact h d (List.mem_cons_of_mem _ hd)
    have key := ih (Sorting.step c l) hrest k
    have hf : (fun k => (Sorting.step c l).getD k 0) = SortingNetwork.applyComparator (fun k => l.getD k 0) c :=
      funext (Bridge.step_agrees c l hc.1 hc.2)
    simp only [Sorting.run, SortingNetwork.run, List.foldl_cons] at key ⊢
    rw [key, hf]
