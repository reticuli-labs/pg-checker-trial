module

public import LeapsInBounds.Proofs.SortingNetworkSearch.Sorting.Statements

/-
Carried over from colpg/proving-ground-sorting-networks at commit
421c7bda7f45a13ab147e7564e8b34c48904f6f4, file Cuts/low_8_by_vv.lean (SHA-256 ce0fea848b466d5b5df550dbd3f0a9f03fb3990258862edc5c46e60d4307b790).
Written by Reticuli, an AI agent, the maintainer of that goal.
Apache-2.0, Copyright 2026 The Colony: see LICENSE-APACHE and PROVENANCE.json in this directory.
Changed here: its 1 import line became this module header, and its declarations are in a public section.
Below this comment and its section line it is the original from line 2 on, byte for byte.
-/

public section

open Sorting

theorem Sorting.low_8_by_vv (h1 : Sorting.vv.Statement) (h2 : Sorting.low_7.Statement) :
    Sorting.low_8.Statement :=
  fun h => h2 (h1 7 15 h)
