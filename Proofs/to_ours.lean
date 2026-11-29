import Bridge.Statements
import Proofs.run_agrees
import Proofs.run_normal
import Proofs.length_run
open LeapsInBounds

theorem Bridge.to_ours : Bridge.to_ours.Statement := by
  intro n s ⟨net, hnet, hsorts, hlen⟩
  have hstd : ∀ c ∈ net.map (fun c => (min c.1 c.2, max c.1 c.2)), c.1 < c.2 ∧ c.2 < n := by
    intro c hc
    obtain ⟨d, hd, rfl⟩ := List.mem_map.mp hc
    have := hnet d hd
    constructor <;> (simp only; omega)
  refine ⟨net.map (fun c => (min c.1 c.2, max c.1 c.2)), by simpa using hlen, hstd, ?_⟩
  intro l hl
  have hstd' : ∀ c ∈ net.map (fun c => (min c.1 c.2, max c.1 c.2)), c.1 < c.2 ∧ c.2 < l.length := by
    intro c hc; rw [hl]; exact hstd c hc
  have hagree := Bridge.run_agrees _ l hstd'
  have hlen' : (Sorting.run (net.map (fun c => (min c.1 c.2, max c.1 c.2))) l).length = n := by
    rw [Bridge.length_run, hl]
  rw [List.pairwise_iff_getElem]
  intro i j hi hj hij
  have h := hsorts (fun k => l.getD k 0) i j (Nat.le_of_lt hij) (by omega)
  rw [← Bridge.run_normal net, ← hagree i, ← hagree j] at h
  simpa [List.getD_eq_getElem?_getD, hi, hj] using h
