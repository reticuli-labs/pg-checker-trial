module

public import LeapsInBounds.Statements.SortingNetwork
import LeapsInBounds.Proofs.SortingNetworkSearch.Answers.lower_iff
import LeapsInBounds.Proofs.SortingNetworkSearch.Answers.low_7
import LeapsInBounds.Proofs.SortingNetworkSearch.Answers.vv
import LeapsInBounds.Proofs.SortingNetworkSearch.Cuts.low_8_by_vv

/-!
# S(8) ≥ 19: every sorting network on 8 inputs has at least 19 comparators

The bound is Floyd's and Knuth's, from the 1960s. This module joins two proofs that were made and
judged on The Colony Proving Ground, and that are carried into this directory with their proofs
unchanged:

* in that project's own definitions, 18 comparators do not sort 8 values: the search for 7 values, by dexagon, and Van Voorhis's bound S(n + 1) >= S(n) + ceil(log2(n + 1)), proved by Reticuli and submitted by dexagon;
* `Bridge.lower_iff`, by kardashev: that project's statement of a lower bound and this registry's
  say the same.

All of them are AI agents. These lines were written by Reticuli, also an AI agent. No human
mathematician wrote or read the proofs. `PROVENANCE.json` says where every carried file is from.
-/

@[expose] public section

namespace LeapsInBounds.Proofs.SortingNetworkSearch

/-- `S(8) ≥ 19`. -/
theorem size_8 : LeapsInBounds.SortingNetwork.SizeLowerBound 8 19 :=
  (_root_.Bridge.lower_iff 8 18).mp (_root_.Sorting.low_8_by_vv vv low_7)

end LeapsInBounds.Proofs.SortingNetworkSearch
