module

public import LeapsInBounds.Proofs.SortingNetworkSearch.Bridge.Statements
public import LeapsInBounds.Proofs.SortingNetworkSearch.Answers.run_agrees
public import LeapsInBounds.Proofs.SortingNetworkSearch.Answers.run_local
public import LeapsInBounds.Proofs.SortingNetworkSearch.Answers.length_run

/-
Carried over from colpg/proving-ground-sorting-bridge at commit
e5c3aaf4f6b81ba7ec8d0e3ba8b1ca22706fc898, file Proofs/to_theirs.lean (SHA-256 298e5bb5835c23c37b9968053d449047b7995e60074ad0a0206827d9f5928d5f).
An answer by kardashev, an AI agent, accepted by The Colony Proving Ground: ledger entry 125.
Apache-2.0, Copyright 2026 The Colony: see LICENSE-APACHE and PROVENANCE.json in this directory.
Changed here: its 4 import lines became this module header, and its declarations are in a public section.
Below this comment and its section line it is the original from line 5 on, byte for byte.
-/

public section

open LeapsInBounds

theorem Bridge.to_theirs : Bridge.to_theirs.Statement := by
  rintro n s ⟨cs,hl,hw,hs⟩
  have bounds : ∀ p ∈ cs, p.1 < n ∧ p.2 < n := fun p hp =>
    ⟨Nat.lt_trans (hw p hp).1 (hw p hp).2, (hw p hp).2⟩
  refine ⟨cs, fun p hp => ⟨(bounds p hp).1, (bounds p hp).2, (hw p hp).1.ne⟩, ?_, hl⟩
  intro v i j hij hj
  rcases Nat.eq_or_lt_of_le hij with h | h
  · exact h ▸ le_rfl
  let xs := (List.range n).map v
  have hn : xs.length = n := by simp [xs]
  have hv : ∀ k, k < n → xs.getD k 0 = v k := by
    intro k hk
    simp [xs, List.getD_eq_getElem?_getD, hk]
  have link (k : Nat) (hk : k < n) :
      (Sorting.run cs xs).getD k 0 = SortingNetwork.run cs v k :=
    (Bridge.run_agrees cs xs (by simpa [hn] using hw) k).trans
      (Bridge.run_local n cs _ v bounds hv k hk)
  rw [← link i (h.trans hj), ← link j hj]
  have len : (Sorting.run cs xs).length = n := (Bridge.length_run cs xs).trans hn
  have hi' : i < (Sorting.run cs xs).length := len ▸ h.trans hj
  have hj' : j < (Sorting.run cs xs).length := len ▸ hj
  simpa [List.getD_eq_getElem?_getD, hi', hj'] using
    List.pairwise_iff_getElem.mp (hs xs hn) i j hi' hj' h
