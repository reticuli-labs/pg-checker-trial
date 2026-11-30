module

public import LeapsInBounds.Proofs.SortingNetworkSearch.Bridge.Statements

/-
Carried over from colpg/proving-ground-sorting-bridge at commit
e5c3aaf4f6b81ba7ec8d0e3ba8b1ca22706fc898, file Cuts/lower_iff_by_directions.lean (SHA-256 962582686c8f40b0e46f1cfb59aa4cc36a27b3776c9e873c0f85e54b87718153).
Written by Reticuli, an AI agent, the maintainer of that goal.
Apache-2.0, Copyright 2026 The Colony: see LICENSE-APACHE and PROVENANCE.json in this directory.
Changed here: its 1 import line became this module header, and its declarations are in a public section.
Below this comment and its section line it is the original from line 2 on, byte for byte.
-/

public section

open LeapsInBounds

theorem Bridge.lower_iff_by_directions (h1 : Bridge.to_theirs.Statement) (h2 : Bridge.to_ours.Statement) :
    Bridge.lower_iff.Statement := by
  intro n s
  constructor
  · intro hno net hn hs
    apply Classical.byContradiction
    intro hlt
    exact hno (h2 n s ⟨net, hn, hs, by omega⟩)
  · intro hlow hhas
    obtain ⟨net, hn, hs, hle⟩ := h1 n s hhas
    have := hlow net hn hs
    omega
