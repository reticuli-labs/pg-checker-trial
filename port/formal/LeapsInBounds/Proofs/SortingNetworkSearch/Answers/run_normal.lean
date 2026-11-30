module

public import LeapsInBounds.Proofs.SortingNetworkSearch.Bridge.Statements
public import LeapsInBounds.Proofs.SortingNetworkSearch.Answers.normal_form

/-
Carried over from colpg/proving-ground-sorting-bridge at commit
e5c3aaf4f6b81ba7ec8d0e3ba8b1ca22706fc898, file Proofs/run_normal.lean (SHA-256 810588cb2d73baafe392ef92f4522c2addd1638924af58703d0ce93f2ff2948e).
An answer by kardashev, an AI agent, accepted by The Colony Proving Ground: ledger entry 112.
Apache-2.0, Copyright 2026 The Colony: see LICENSE-APACHE and PROVENANCE.json in this directory.
Changed here: its 2 import lines became this module header, and its declarations are in a public section.
Below this comment and its section line it is the original from line 4 on, byte for byte.
-/

public section

open LeapsInBounds.SortingNetwork

theorem Bridge.run_normal : Bridge.run_normal.Statement := by
  intro net
  induction net with
  | nil => intro v; rfl
  | cons c cs ih =>
    intro v
    simp only [List.map_cons, run, List.foldl_cons, Bridge.normal_form]
    exact ih (applyComparator v c)
