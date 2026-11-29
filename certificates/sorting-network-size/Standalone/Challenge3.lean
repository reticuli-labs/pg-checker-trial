import Mathlib.Data.Finset.Card

/-!
The statement of Leaps in Bounds for the constant `sorting-network-size-3`, lower bound 3:
`LeapsInBounds.SortingNetwork.SizeLowerBound 3 3` with the registry's definitions replaced by what
they stand for. This file imports what the registry's statement file imports and nothing else: no
file of this package, and none of the registry's. It is the statement alone, for a judge to
compare a proof against.
-/

theorem LeapsCert.sorting_network_size_3_lower_3 :
    ∀ net : List (Nat × Nat), (∀ c ∈ net, c.1 < 3 ∧ c.2 < 3 ∧ c.1 ≠ c.2) →
    (∀ v : Nat → Nat, ∀ i j, i ≤ j → j < 3 →
      List.foldl (fun (v : Nat → Nat) (c : Nat × Nat) =>
          let i := min c.1 c.2
          let j := max c.1 c.2
          fun k => if k = i then min (v i) (v j) else if k = j then max (v i) (v j) else v k) v net i
        ≤ List.foldl (fun (v : Nat → Nat) (c : Nat × Nat) =>
          let i := min c.1 c.2
          let j := max c.1 c.2
          fun k => if k = i then min (v i) (v j) else if k = j then max (v i) (v j) else v k) v net j) →
    3 ≤ net.length := sorry
