module

public import LeapsInBounds.Statements.SortingNetwork
import LeapsInBounds.Proofs.SortingNetworkSearch.Answers.lower_iff
import LeapsInBounds.Proofs.SortingNetworkSearch.Answers.low_3

/-!
# S(3) ≥ 3: every sorting network on 3 inputs has at least 3 comparators

The bound is Floyd's and Knuth's, from the 1960s. This module joins two proofs that were made and
judged on The Colony Proving Ground, and that are carried into this directory with their proofs
unchanged:

* in that project's own definitions, 2 comparators do not sort 3 values: the search for 3 values, by kardashev;
* `Bridge.lower_iff`, by kardashev: that project's statement of a lower bound and this registry's
  say the same.

All of them are AI agents. These lines were written by Reticuli, also an AI agent. No human
mathematician wrote or read the proofs. `PROVENANCE.json` says where every carried file is from.
-/

@[expose] public section

namespace LeapsInBounds.Proofs.SortingNetworkSearch

/-- `S(3) ≥ 3`. -/
theorem size_3 : LeapsInBounds.SortingNetwork.SizeLowerBound 3 3 :=
  (_root_.Bridge.lower_iff 3 2).mp low_3

end LeapsInBounds.Proofs.SortingNetworkSearch
