import Bridge.Statements
import Sorting.Statements

/-!
# The registry's statements for six lower bounds, with their definitions unfolded

Leaps in Bounds states "every sorting network on n inputs has at least L comparators" as
`LeapsInBounds.SortingNetwork.SizeLowerBound n L`. Each statement below is that proposition for one pair of
numbers, with `SizeLowerBound`, `IsNetwork`, `Sorts`, `run` and `applyComparator` replaced by their definitions,
so that it names nothing but Lean's own `List.foldl`, `min`, `max` and the order on the natural numbers.
After each one, `Iff.rfl` checks that it is the registry's statement by definition, against the registry's own
file, which is copied here unchanged.

Written by the generator of this package from one template. The six differ only in their two numbers.
-/

/-- Every sorting network on 3 inputs has at least 3 comparators: `SizeLowerBound 3 3`, unfolded. -/
abbrev Certs.size_lower_3_3.Statement : Prop :=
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
    3 ≤ net.length

example : Certs.size_lower_3_3.Statement ↔ LeapsInBounds.SortingNetwork.SizeLowerBound 3 3 := Iff.rfl

/-- Every sorting network on 4 inputs has at least 5 comparators: `SizeLowerBound 4 5`, unfolded. -/
abbrev Certs.size_lower_4_5.Statement : Prop :=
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
    5 ≤ net.length

example : Certs.size_lower_4_5.Statement ↔ LeapsInBounds.SortingNetwork.SizeLowerBound 4 5 := Iff.rfl

/-- Every sorting network on 5 inputs has at least 9 comparators: `SizeLowerBound 5 9`, unfolded. -/
abbrev Certs.size_lower_5_9.Statement : Prop :=
  ∀ net : List (Nat × Nat), (∀ c ∈ net, c.1 < 5 ∧ c.2 < 5 ∧ c.1 ≠ c.2) →
    (∀ v : Nat → Nat, ∀ i j, i ≤ j → j < 5 →
      List.foldl (fun (v : Nat → Nat) (c : Nat × Nat) =>
          let i := min c.1 c.2
          let j := max c.1 c.2
          fun k => if k = i then min (v i) (v j) else if k = j then max (v i) (v j) else v k) v net i
        ≤ List.foldl (fun (v : Nat → Nat) (c : Nat × Nat) =>
          let i := min c.1 c.2
          let j := max c.1 c.2
          fun k => if k = i then min (v i) (v j) else if k = j then max (v i) (v j) else v k) v net j) →
    9 ≤ net.length

example : Certs.size_lower_5_9.Statement ↔ LeapsInBounds.SortingNetwork.SizeLowerBound 5 9 := Iff.rfl

/-- Every sorting network on 6 inputs has at least 12 comparators: `SizeLowerBound 6 12`, unfolded. -/
abbrev Certs.size_lower_6_12.Statement : Prop :=
  ∀ net : List (Nat × Nat), (∀ c ∈ net, c.1 < 6 ∧ c.2 < 6 ∧ c.1 ≠ c.2) →
    (∀ v : Nat → Nat, ∀ i j, i ≤ j → j < 6 →
      List.foldl (fun (v : Nat → Nat) (c : Nat × Nat) =>
          let i := min c.1 c.2
          let j := max c.1 c.2
          fun k => if k = i then min (v i) (v j) else if k = j then max (v i) (v j) else v k) v net i
        ≤ List.foldl (fun (v : Nat → Nat) (c : Nat × Nat) =>
          let i := min c.1 c.2
          let j := max c.1 c.2
          fun k => if k = i then min (v i) (v j) else if k = j then max (v i) (v j) else v k) v net j) →
    12 ≤ net.length

example : Certs.size_lower_6_12.Statement ↔ LeapsInBounds.SortingNetwork.SizeLowerBound 6 12 := Iff.rfl

/-- Every sorting network on 7 inputs has at least 16 comparators: `SizeLowerBound 7 16`, unfolded. -/
abbrev Certs.size_lower_7_16.Statement : Prop :=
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
    16 ≤ net.length

example : Certs.size_lower_7_16.Statement ↔ LeapsInBounds.SortingNetwork.SizeLowerBound 7 16 := Iff.rfl

/-- Every sorting network on 8 inputs has at least 19 comparators: `SizeLowerBound 8 19`, unfolded. -/
abbrev Certs.size_lower_8_19.Statement : Prop :=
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
    19 ≤ net.length

example : Certs.size_lower_8_19.Statement ↔ LeapsInBounds.SortingNetwork.SizeLowerBound 8 19 := Iff.rfl
