import Mathlib.Data.Finset.Card

/-!
The statement of Leaps in Bounds for the constant `sorting-network-size-7`, lower bound 16:
`LeapsInBounds.SortingNetwork.SizeLowerBound 7 16` with the registry's definitions replaced by what
they stand for. This file imports what the registry's statement file imports and nothing else: no
file of this package, and none of the registry's. It is the statement alone, for a judge to
compare a proof against.
-/

theorem LeapsCert.sorting_network_size_7_lower_16 :
    ∀ net : List (Nat × Nat), (∀ c ∈ net, c.1 < 7 ∧ c.2 < 7 ∧ c.1 ≠ c.2) →
    (∀ v : Nat → Nat, ∀ i j, i ≤ j → j < 7 →
      List.foldl (fun (v : Nat → Nat) (c : Nat × Nat) =>
          let i := min c.1 c.2
          let j := max c.1 c.2
          fun k => if k = i then min (v i) (v j) else if k = j then max (v i) (v j) else v k) v net i
        ≤ List.foldl (fun (v : Nat → Nat) (c : Nat × Nat) =>
          let i := min c.1 c.2
          let j := max c.1 c.2
          fun k => if k = i then min (v i) (v j) else if k = j then max (v i) (v j) else v k) v net j) →
    16 ≤ net.length := sorry
