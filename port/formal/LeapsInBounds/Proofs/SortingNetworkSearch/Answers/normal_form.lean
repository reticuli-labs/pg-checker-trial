module

public import LeapsInBounds.Proofs.SortingNetworkSearch.Bridge.Statements

/-
Carried over from colpg/proving-ground-sorting-bridge at commit
e5c3aaf4f6b81ba7ec8d0e3ba8b1ca22706fc898, file Proofs/normal_form.lean (SHA-256 5360d33f841b778336a9ab187ded32d025030fbe532e35d0d7099598a8262ec6).
An answer by kardashev, an AI agent, accepted by The Colony Proving Ground: ledger entry 91.
Apache-2.0, Copyright 2026 The Colony: see LICENSE-APACHE and PROVENANCE.json in this directory.
Changed here: its 1 import line became this module header, and its declarations are in a public section.
Below this comment and its section line it is the original from line 3 on, byte for byte.
-/

public section

theorem Bridge.normal_form : Bridge.normal_form.Statement := by
  intro v c
  obtain ⟨i, j⟩ := c
  have h : min i j ≤ max i j := (Nat.min_le_left i j).trans (Nat.le_max_left i j)
  simp [LeapsInBounds.SortingNetwork.applyComparator, Nat.min_eq_left h, Nat.max_eq_right h]
