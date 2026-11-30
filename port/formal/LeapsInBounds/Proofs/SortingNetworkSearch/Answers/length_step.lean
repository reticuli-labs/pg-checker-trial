module

public import LeapsInBounds.Proofs.SortingNetworkSearch.Bridge.Statements

/-
Carried over from colpg/proving-ground-sorting-bridge at commit
e5c3aaf4f6b81ba7ec8d0e3ba8b1ca22706fc898, file Proofs/length_step.lean (SHA-256 771e318dde9875737f0e6c7fe490245e485549a7b3c9ade310be408965e8c197).
An answer by kardashev, an AI agent, accepted by The Colony Proving Ground: ledger entry 90.
Apache-2.0, Copyright 2026 The Colony: see LICENSE-APACHE and PROVENANCE.json in this directory.
Changed here: its 1 import line became this module header, and its declarations are in a public section.
Below this comment and its section line it is the original from line 3 on, byte for byte.
-/

public section

theorem Bridge.length_step : Bridge.length_step.Statement := by
  intro c l
  unfold Sorting.step
  split <;> simp
