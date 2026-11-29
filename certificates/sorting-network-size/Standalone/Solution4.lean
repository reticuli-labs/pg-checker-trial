import Mathlib.Data.Finset.Card
import Proofs.size_lower_4_5

/-!
The proof for `Standalone/Challenge4.lean`: the same statement, word for word, proved by the
certificate of this package.
-/

theorem LeapsCert.sorting_network_size_4_lower_5 :
    ∀ net : List (Nat × Nat), (∀ c ∈ net, c.1 < 4 ∧ c.2 < 4 ∧ c.1 ≠ c.2) →
    (∀ v : Nat → Nat, ∀ i j, i ≤ j → j < 4 →
      List.foldl (fun (v : Nat → Nat) (c : Nat × Nat) =>
          let i := min c.1 c.2
          let j := max c.1 c.2
          fun k => if k = i then min (v i) (v j) else if k = j then max (v i) (v j) else v k) v net i
        ≤ List.foldl (fun (v : Nat → Nat) (c : Nat × Nat) =>
          let i := min c.1 c.2
          let j := max c.1 c.2
          fun k => if k = i then min (v i) (v j) else if k = j then max (v i) (v j) else v k) v net j) →
    5 ≤ net.length :=
  Certs.size_lower_4_5
