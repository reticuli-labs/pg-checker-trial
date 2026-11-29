import Bridge.Statements
open LeapsInBounds

theorem Bridge.run_local : Bridge.run_local.Statement := by
  intro n net
  induction net with
  | nil => intro v w _ h k hk; exact h k hk
  | cons c net ih =>
    intro v w hnet h k hk
    have hc := hnet c (List.mem_cons_self ..)
    have hi : min c.1 c.2 < n := by omega
    have hj : max c.1 c.2 < n := by omega
    have hstep : ∀ k, k < n → SortingNetwork.applyComparator v c k = SortingNetwork.applyComparator w c k := by
      intro k hk
      simp only [SortingNetwork.applyComparator, h _ hi, h _ hj, h k hk]
    simp only [SortingNetwork.run, List.foldl_cons]
    exact ih _ _ (fun d hd => hnet d (List.mem_cons_of_mem _ hd)) hstep k hk
