import Bridge.Statements
import Proofs.run_agrees
import Proofs.run_normal
import Proofs.length_run
open LeapsInBounds

private def orient (p : Nat × Nat) := (min p.1 p.2, max p.1 p.2)

private theorem oriented {n cs} (h : SortingNetwork.IsNetwork n cs) :
    ∀ p ∈ cs.map orient, p.1 < p.2 ∧ p.2 < n := by
  intro p hp
  obtain ⟨⟨a,b⟩, hab, rfl⟩ := List.mem_map.mp hp
  obtain ⟨ha,hb,hn⟩ := h _ hab
  simp only [orient, Prod.mk.injEq] at *
  constructor <;> omega

theorem Bridge.to_ours : Bridge.to_ours.Statement := by
  rintro n s ⟨cs,hw,hs,hsize⟩
  refine ⟨cs.map orient, by simpa using hsize, oriented hw, ?_⟩
  intro x hx
  have agree := Bridge.run_agrees (cs.map orient) x (hx ▸ oriented hw)
  have same := Bridge.run_normal cs (fun i => x.getD i 0)
  have compare (i j : Nat) (hij : i < j) (hj : j < n) :
      (Sorting.run (cs.map orient) x).getD i 0 ≤ (Sorting.run (cs.map orient) x).getD j 0 := by
    rw [agree, agree, show SortingNetwork.run (cs.map orient) (fun k => x.getD k 0) = _ from same]
    exact hs _ i j hij.le hj
  rw [List.pairwise_iff_getElem]
  intro i j hi hj hij
  have h := compare i j hij (by simpa [Bridge.length_run, hx] using hj)
  simpa [List.getD_eq_getElem?_getD, hi, hj] using h
