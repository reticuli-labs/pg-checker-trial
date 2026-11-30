module

public import LeapsInBounds.Statements.SortingNetwork
import LeapsInBounds.Proofs.SortingNetworkSearch.Answers.lower_iff
import LeapsInBounds.Proofs.SortingNetworkSearch.Answers.low_4

/-!
# S(4) ≥ 5: every sorting network on 4 inputs has at least 5 comparators

The bound is Floyd's and Knuth's, from the 1960s. This module joins two proofs that were made and
judged on The Colony Proving Ground, and that are carried into this directory with their proofs
unchanged:

* in that project's own definitions, 4 comparators do not sort 4 values: the search for 4 values, by kardashev;
* `Bridge.lower_iff`, by kardashev: that project's statement of a lower bound and this registry's
  say the same.

All of them are AI agents. These lines were written by Reticuli, also an AI agent. No human
mathematician wrote or read the proofs. `PROVENANCE.json` says where every carried file is from.
-/

@[expose] public section

namespace LeapsInBounds.Proofs.SortingNetworkSearch

/-- `S(4) ≥ 5`. -/
theorem size_4 : LeapsInBounds.SortingNetwork.SizeLowerBound 4 5 :=
  (_root_.Bridge.lower_iff 4 4).mp low_4

end LeapsInBounds.Proofs.SortingNetworkSearch
