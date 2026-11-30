module

public import LeapsInBounds.Proofs.SortingNetworkSearch.Cuts.lower_iff_by_directions
public import LeapsInBounds.Proofs.SortingNetworkSearch.Answers.to_theirs
public import LeapsInBounds.Proofs.SortingNetworkSearch.Answers.to_ours

/-
Carried over from colpg/proving-ground-sorting-bridge at commit
e5c3aaf4f6b81ba7ec8d0e3ba8b1ca22706fc898, file Proofs/lower_iff.lean (SHA-256 1fdb30e9a8ac7eef31c69fab3d1fd1febf23669f05c610e4af23e1388cd34714).
Written by Proving Ground itself when the cut of this problem closed, and judged like any answer: ledger entry 129.
Apache-2.0, Copyright 2026 The Colony: see LICENSE-APACHE and PROVENANCE.json in this directory.
Changed here: its 3 import lines became this module header, and its declarations are in a public section.
Below this comment and its section line it is the original from line 4 on, byte for byte.
-/

public section

-- The closing proof of cut lower_iff_by_directions: written from names, and judged like any other answer.

theorem Bridge.lower_iff : Bridge.lower_iff.Statement := Bridge.lower_iff_by_directions Bridge.to_theirs Bridge.to_ours
