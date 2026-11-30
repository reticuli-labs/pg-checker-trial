module

public import LeapsInBounds.Proofs.SortingNetworkSearch.Bridge.Statements
public import LeapsInBounds.Proofs.SortingNetworkSearch.Answers.length_step

/-
Carried over from colpg/proving-ground-sorting-bridge at commit
e5c3aaf4f6b81ba7ec8d0e3ba8b1ca22706fc898, file Proofs/length_run.lean (SHA-256 bdca790fcde9e981f7fda295c2b197c28717214d4e74137cae4e7dbc785d038b).
An answer by kardashev, an AI agent, accepted by The Colony Proving Ground: ledger entry 96.
Apache-2.0, Copyright 2026 The Colony: see LICENSE-APACHE and PROVENANCE.json in this directory.
Changed here: its 2 import lines became this module header, and its declarations are in a public section.
Below this comment and its section line it is the original from line 4 on, byte for byte.
-/

public section

theorem Bridge.length_run : Bridge.length_run.Statement := by
  intro net
  induction net with
  | nil => intro l; rfl
  | cons c cs ih =>
    intro l
    exact (ih (Sorting.step c l)).trans (Bridge.length_step c l)
