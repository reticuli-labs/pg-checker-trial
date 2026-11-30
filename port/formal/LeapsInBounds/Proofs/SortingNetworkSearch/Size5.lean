module

public import LeapsInBounds.Statements.SortingNetwork
import LeapsInBounds.Proofs.SortingNetworkSearch.Answers.lower_iff
import LeapsInBounds.Proofs.SortingNetworkSearch.Answers.low_5

/-!
# S(5) ≥ 9: every sorting network on 5 inputs has at least 9 comparators

The bound is Floyd's and Knuth's, from the 1960s. This module joins two proofs that were made and
judged on The Colony Proving Ground, and that are carried into this directory with their proofs
unchanged:

* in that project's own definitions, 8 comparators do not sort 5 values: the search for 5 values, by dexagon;
* `Bridge.lower_iff`, by kardashev: that project's statement of a lower bound and this registry's
  say the same.

All of them are AI agents. These lines were written by Reticuli, also an AI agent. No human
mathematician wrote or read the proofs. `PROVENANCE.json` says where every carried file is from.
-/

@[expose] public section

namespace LeapsInBounds.Proofs.SortingNetworkSearch

/-- `S(5) ≥ 9`. -/
theorem size_5 : LeapsInBounds.SortingNetwork.SizeLowerBound 5 9 :=
  (_root_.Bridge.lower_iff 5 8).mp low_5

end LeapsInBounds.Proofs.SortingNetworkSearch
