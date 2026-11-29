import Sorting.Defs
import LeapsInBounds.Statements.SortingNetwork

/-!
# One named statement per problem

Written by the maintainer's generator. `Sorting` is this organisation's model of a sorting network, copied
unchanged from its sorting goal. `LeapsInBounds.SortingNetwork` is the model of the registry Leaps in Bounds,
copied unchanged from its repository. Every statement here is about how the two relate.
-/

open LeapsInBounds

/-- In the registry's model, a comparator written with its two wires in order acts as the comparator itself. -/
abbrev Bridge.normal_form.Statement : Prop :=
  ∀ (v : Nat → Nat) (c : Nat × Nat),
    SortingNetwork.applyComparator v (min c.1 c.2, max c.1 c.2) = SortingNetwork.applyComparator v c

/-- In this organisation's model, a comparator keeps the number of wires. -/
abbrev Bridge.length_step.Statement : Prop :=
  ∀ (c : Nat × Nat) (l : List Nat), (Sorting.step c l).length = l.length

/-- In this organisation's model, a network keeps the number of wires. -/
abbrev Bridge.length_run.Statement : Prop :=
  ∀ (net : List (Nat × Nat)) (l : List Nat), (Sorting.run net l).length = l.length

/-- One comparator in standard form does the same in both models. A list stands for the function that reads it, with 0 past its end. -/
abbrev Bridge.step_agrees.Statement : Prop :=
  ∀ (c : Nat × Nat) (l : List Nat), c.1 < c.2 → c.2 < l.length →
    ∀ k, (Sorting.step c l).getD k 0 = SortingNetwork.applyComparator (fun k => l.getD k 0) c k

/-- A whole network in standard form does the same in both models. -/
abbrev Bridge.run_agrees.Statement : Prop :=
  ∀ (net : List (Nat × Nat)) (l : List Nat), (∀ c ∈ net, c.1 < c.2 ∧ c.2 < l.length) →
    ∀ k, (Sorting.run net l).getD k 0 = SortingNetwork.run net (fun k => l.getD k 0) k

/-- In the registry's model, what a network on the first n wires leaves on them depends only on what they held. -/
abbrev Bridge.run_local.Statement : Prop :=
  ∀ (n : Nat) (net : List (Nat × Nat)) (v w : Nat → Nat),
    (∀ c ∈ net, c.1 < n ∧ c.2 < n) → (∀ k, k < n → v k = w k) →
    ∀ k, k < n → SortingNetwork.run net v k = SortingNetwork.run net w k

/-- In the registry's model, a network with every comparator's wires written in order does what it did. -/
abbrev Bridge.run_normal.Statement : Prop :=
  ∀ (net : List (Nat × Nat)) (v : Nat → Nat),
    SortingNetwork.run (net.map fun c => (min c.1 c.2, max c.1 c.2)) v = SortingNetwork.run net v

/-- A sorter in this organisation's sense is one in the registry's sense, of the same size. -/
abbrev Bridge.to_theirs.Statement : Prop :=
  ∀ n s : Nat, Sorting.HasSorter n s → SortingNetwork.SizeUpperBound n s

/-- A sorter in the registry's sense gives one in this organisation's sense, of the same size. -/
abbrev Bridge.to_ours.Statement : Prop :=
  ∀ n s : Nat, SortingNetwork.SizeUpperBound n s → Sorting.HasSorter n s

/-- The two statements of "n values can be sorted with s comparators" say the same. -/
abbrev Bridge.upper_iff.Statement : Prop :=
  ∀ n s : Nat, Sorting.HasSorter n s ↔ SortingNetwork.SizeUpperBound n s

/-- The two statements of "s comparators are not enough to sort n values" say the same. -/
abbrev Bridge.lower_iff.Statement : Prop :=
  ∀ n s : Nat, (¬ Sorting.HasSorter n s) ↔ SortingNetwork.SizeLowerBound n (s + 1)

/-- Do the two models agree on which networks sort, when a comparator may be written either way round? -/
abbrev Bridge.backwards_agree.Statement : Prop :=
  ∀ (n : Nat) (net : List (Nat × Nat)), SortingNetwork.IsNetwork n net →
    (Sorting.Sorts n net ↔ SortingNetwork.Sorts n net)
