import Bridge.Statements

open LeapsInBounds.SortingNetwork

theorem Bridge.run_local : Bridge.run_local.Statement := by
  intro n net
  induction net with
  | nil => intro v w _ same; exact same
  | cons c cs ih =>
    intro v w valid same
    apply ih (applyComparator v c) (applyComparator w c)
    · intro d hd
      exact valid d (List.mem_cons_of_mem c hd)
    · intro k hk
      obtain ⟨hi, hj⟩ := valid c (by simp)
      have small : min c.1 c.2 < n := (Nat.min_le_left _ _).trans_lt hi
      have large : max c.1 c.2 < n := by omega
      simp only [applyComparator, same _ small, same _ large, same k hk]
