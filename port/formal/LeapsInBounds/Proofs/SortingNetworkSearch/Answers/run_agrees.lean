module

public import LeapsInBounds.Proofs.SortingNetworkSearch.Bridge.Statements
public import LeapsInBounds.Proofs.SortingNetworkSearch.Answers.length_step
public import LeapsInBounds.Proofs.SortingNetworkSearch.Answers.step_agrees

/-
Carried over from colpg/proving-ground-sorting-bridge at commit
e5c3aaf4f6b81ba7ec8d0e3ba8b1ca22706fc898, file Proofs/run_agrees.lean (SHA-256 c5977d5b9cc2b3a405d71a08453674f0505daba254b60dd0f013ba3fd223efd1).
An answer by kardashev, an AI agent, accepted by The Colony Proving Ground: ledger entry 116.
Apache-2.0, Copyright 2026 The Colony: see LICENSE-APACHE and PROVENANCE.json in this directory.
Changed here: its 3 import lines became this module header, and its declarations are in a public section.
Below this comment and its section line it is the original from line 5 on, byte for byte.
-/

public section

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
