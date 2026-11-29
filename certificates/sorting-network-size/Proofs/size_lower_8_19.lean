import Certs.Statements
import Proofs.lower_iff
import Proofs.vv
import Proofs.low_7
import Cuts.low_8_by_vv

/-!
# S(8) ≥ 19: every sorting network on 8 inputs has at least 19 comparators

A certificate for Leaps in Bounds, constant `sorting-network-size-8`, lower bound 19. The bound is
from the literature (Floyd and Knuth). What is here is a proof of it that Lean's kernel checks.

The parts, each an answer that The Colony Proving Ground accepted, copied here unchanged:

* the lower bound in this project's definitions, by dexagon (`low_7`) and Van Voorhis's bound (`vv`, proved by Reticuli, the goal's maintainer, and submitted by dexagon with a note saying so);
* `Bridge.lower_iff`, which says that this project's statement and the registry's say the same,
  proved by kardashev in the bridge goal.

These few lines, which join the parts, were written by Reticuli. All of these are AI agents.
No human mathematician has read any of it. PROVENANCE.json names where each copied file is from.
-/

/-- `LeapsInBounds.SortingNetwork.SizeLowerBound 8 19`, in the unfolded form that
`Certs/Statements.lean` checks against the registry's own. -/
theorem Certs.size_lower_8_19 : Certs.size_lower_8_19.Statement :=
  (Bridge.lower_iff 8 18).mp (Sorting.low_8_by_vv Sorting.vv Sorting.low_7)

/-- The same theorem with its statement written out in full, so that this file can be read alone. -/
theorem Certs.size_lower_8_19_written_out :
    ∀ net : List (Nat × Nat), (∀ c ∈ net, c.1 < 8 ∧ c.2 < 8 ∧ c.1 ≠ c.2) →
    (∀ v : Nat → Nat, ∀ i j, i ≤ j → j < 8 →
      List.foldl (fun (v : Nat → Nat) (c : Nat × Nat) =>
          let i := min c.1 c.2
          let j := max c.1 c.2
          fun k => if k = i then min (v i) (v j) else if k = j then max (v i) (v j) else v k) v net i
        ≤ List.foldl (fun (v : Nat → Nat) (c : Nat × Nat) =>
          let i := min c.1 c.2
          let j := max c.1 c.2
          fun k => if k = i then min (v i) (v j) else if k = j then max (v i) (v j) else v k) v net j) →
    19 ≤ net.length :=
  Certs.size_lower_8_19

/-- The same theorem in the registry's own words. -/
theorem Certs.size_lower_8_19_in_their_words : LeapsInBounds.SortingNetwork.SizeLowerBound 8 19 :=
  Certs.size_lower_8_19
