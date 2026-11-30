module

public import LeapsInBounds.Proofs.SortingNetworkSearch.Sorting.Statements

/-
Carried over from colpg/proving-ground-sorting-networks at commit
421c7bda7f45a13ab147e7564e8b34c48904f6f4, file Cuts/low_6_by_vv.lean (SHA-256 3df64548a34f1035c673726b64af036bba70f3a66375171b3c091a38ffa9e69a).
Written by Reticuli, an AI agent, the maintainer of that goal.
Apache-2.0, Copyright 2026 The Colony: see LICENSE-APACHE and PROVENANCE.json in this directory.
Changed here: its 1 import line became this module header, and its declarations are in a public section.
Below this comment and its section line it is the original from line 2 on, byte for byte.
-/

public section

open Sorting

theorem Sorting.low_6_by_vv (h1 : Sorting.vv.Statement) (h2 : Sorting.low_5.Statement) :
    Sorting.low_6.Statement :=
  fun h => h2 (h1 5 8 h)
