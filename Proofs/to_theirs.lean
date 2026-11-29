import Bridge.Statements
import Proofs.run_agrees
import Proofs.run_local
import Proofs.length_run
open LeapsInBounds

theorem Bridge.to_theirs : Bridge.to_theirs.Statement := by
  intro n s ⟨net, hlen, hstd, hsorts⟩
  refine ⟨net, ?_, ?_, hlen⟩
  · intro c hc
    have := hstd c hc
    exact ⟨by omega, this.2, by omega⟩
  · intro v i j hij hj
    have hi : i < n := by omega
    have hl : ((List.range n).map v).length = n := by simp
    have hpw := hsorts ((List.range n).map v) hl
    have hstd' : ∀ c ∈ net, c.1 < c.2 ∧ c.2 < ((List.range n).map v).length := by
      intro c hc; rw [hl]; exact hstd c hc
    have hagree := Bridge.run_agrees net ((List.range n).map v) hstd'
    have hloc : ∀ k, k < n →
        SortingNetwork.run net (fun k => ((List.range n).map v).getD k 0) k = SortingNetwork.run net v k :=
      Bridge.run_local n net _ _ (fun c hc => by have := hstd c hc; exact ⟨by omega, this.2⟩)
        (fun k hk => by simp [List.getD_eq_getElem?_getD, hk])
    have hlen' : (Sorting.run net ((List.range n).map v)).length = n := by rw [Bridge.length_run, hl]
    rw [← hloc i hi, ← hloc j hj, ← hagree i, ← hagree j]
    rcases Nat.lt_or_eq_of_le hij with hlt | heq
    · have := List.pairwise_iff_getElem.mp hpw i j (by omega) (by omega) hlt
      simpa [List.getD_eq_getElem?_getD, hlen', hi, hj] using this
    · subst heq; exact Nat.le_refl _
