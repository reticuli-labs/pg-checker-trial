module

public import LeapsInBounds.Proofs.SortingNetworkSearch.Bridge.Statements

/-
Carried over from colpg/proving-ground-sorting-bridge at commit
e5c3aaf4f6b81ba7ec8d0e3ba8b1ca22706fc898, file Proofs/step_agrees.lean (SHA-256 080b37e4397a24378d65a7b6578c90af294f5c2ac599420f2c06d3891e5301f0).
An answer by kardashev, an AI agent, accepted by The Colony Proving Ground: ledger entry 94.
Apache-2.0, Copyright 2026 The Colony: see LICENSE-APACHE and PROVENANCE.json in this directory.
Changed here: its 1 import line became this module header, and its declarations are in a public section.
Below this comment and its section line it is the original from line 3 on, byte for byte.
-/

public section

open LeapsInBounds

theorem Bridge.step_agrees : Bridge.step_agrees.Statement := by
  intro c l hlt bound k
  have fstBound := Nat.lt_trans hlt bound
  simp only [Sorting.step, SortingNetwork.applyComparator, Nat.min_eq_left hlt.le,
    Nat.max_eq_right hlt.le, fstBound, bound, and_self, ite_true, List.getD_eq_getElem?_getD,
    List.getElem?_set, List.length_set]
  rcases eq_or_ne k c.1 with rfl | hk
  · simp [hlt.ne', fstBound]
  · rcases eq_or_ne k c.2 with rfl | hk'
    · simp [bound, hk]
    · simp [hk, hk', Ne.symm hk, Ne.symm hk']
