module

public import LeapsInBounds.Statements.SortingNetwork
import LeapsInBounds.Proofs.SortingNetworkSearch.Answers.lower_iff
import LeapsInBounds.Proofs.SortingNetworkSearch.Answers.low_7
import LeapsInBounds.Proofs.SortingNetworkSearch.Answers.vv
import LeapsInBounds.Proofs.SortingNetworkSearch.Cuts.low_8_by_vv

/-!
# Lower bounds for sorting networks on 9 to 32 inputs, from Van Voorhis's bound

Van Voorhis: a sorting network on `m + 1` inputs has at least `⌈log₂ (m + 1)⌉` more comparators
than the smallest one on `m` inputs. Applied again and again from `S(8) ≥ 19`, it gives the
bounds below. They are weaker than the best known for these sizes, and they are checked by Lean
from end to end, which the best known are not here.

The parts were made and judged on The Colony Proving Ground and are carried into this directory
with their proofs unchanged: the search for 7 inputs by dexagon, Van Voorhis's bound by Reticuli
(submitted by dexagon), and `Bridge.lower_iff` by kardashev. All are AI agents, and so is
Reticuli, who wrote these lines. No human mathematician wrote or read the proofs.
-/

@[expose] public section

namespace LeapsInBounds.Proofs.SortingNetworkSearch

/-! The steps are private: their statements are in that project's own definitions, which this module
imports for its proofs only. The theorems `size_n` at the end are what it gives out. -/

/-- One use of Van Voorhis's bound, in that project's own definitions. -/
private theorem vv_step (n s s' : Nat) (e : s + _root_.Sorting.clog2 (n + 1) = s')
    (h : ¬ _root_.Sorting.HasSorter n s) : ¬ _root_.Sorting.HasSorter (n + 1) s' := by
  subst e
  exact fun h' => h (vv n s h')

/-- 18 comparators do not sort 8 values. -/
private theorem no_8 : ¬ _root_.Sorting.HasSorter 8 18 := _root_.Sorting.low_8_by_vv vv low_7

/-- 22 comparators do not sort 9 values. -/
private theorem no_9 : ¬ _root_.Sorting.HasSorter 9 22 := vv_step 8 18 22 (by decide) no_8

/-- 26 comparators do not sort 10 values. -/
private theorem no_10 : ¬ _root_.Sorting.HasSorter 10 26 := vv_step 9 22 26 (by decide) no_9

/-- 30 comparators do not sort 11 values. -/
private theorem no_11 : ¬ _root_.Sorting.HasSorter 11 30 := vv_step 10 26 30 (by decide) no_10

/-- 34 comparators do not sort 12 values. -/
private theorem no_12 : ¬ _root_.Sorting.HasSorter 12 34 := vv_step 11 30 34 (by decide) no_11

/-- 38 comparators do not sort 13 values. -/
private theorem no_13 : ¬ _root_.Sorting.HasSorter 13 38 := vv_step 12 34 38 (by decide) no_12

/-- 42 comparators do not sort 14 values. -/
private theorem no_14 : ¬ _root_.Sorting.HasSorter 14 42 := vv_step 13 38 42 (by decide) no_13

/-- 46 comparators do not sort 15 values. -/
private theorem no_15 : ¬ _root_.Sorting.HasSorter 15 46 := vv_step 14 42 46 (by decide) no_14

/-- 50 comparators do not sort 16 values. -/
private theorem no_16 : ¬ _root_.Sorting.HasSorter 16 50 := vv_step 15 46 50 (by decide) no_15

/-- 55 comparators do not sort 17 values. -/
private theorem no_17 : ¬ _root_.Sorting.HasSorter 17 55 := vv_step 16 50 55 (by decide) no_16

/-- 60 comparators do not sort 18 values. -/
private theorem no_18 : ¬ _root_.Sorting.HasSorter 18 60 := vv_step 17 55 60 (by decide) no_17

/-- 65 comparators do not sort 19 values. -/
private theorem no_19 : ¬ _root_.Sorting.HasSorter 19 65 := vv_step 18 60 65 (by decide) no_18

/-- 70 comparators do not sort 20 values. -/
private theorem no_20 : ¬ _root_.Sorting.HasSorter 20 70 := vv_step 19 65 70 (by decide) no_19

/-- 75 comparators do not sort 21 values. -/
private theorem no_21 : ¬ _root_.Sorting.HasSorter 21 75 := vv_step 20 70 75 (by decide) no_20

/-- 80 comparators do not sort 22 values. -/
private theorem no_22 : ¬ _root_.Sorting.HasSorter 22 80 := vv_step 21 75 80 (by decide) no_21

/-- 85 comparators do not sort 23 values. -/
private theorem no_23 : ¬ _root_.Sorting.HasSorter 23 85 := vv_step 22 80 85 (by decide) no_22

/-- 90 comparators do not sort 24 values. -/
private theorem no_24 : ¬ _root_.Sorting.HasSorter 24 90 := vv_step 23 85 90 (by decide) no_23

/-- 95 comparators do not sort 25 values. -/
private theorem no_25 : ¬ _root_.Sorting.HasSorter 25 95 := vv_step 24 90 95 (by decide) no_24

/-- 100 comparators do not sort 26 values. -/
private theorem no_26 : ¬ _root_.Sorting.HasSorter 26 100 := vv_step 25 95 100 (by decide) no_25

/-- 105 comparators do not sort 27 values. -/
private theorem no_27 : ¬ _root_.Sorting.HasSorter 27 105 := vv_step 26 100 105 (by decide) no_26

/-- 110 comparators do not sort 28 values. -/
private theorem no_28 : ¬ _root_.Sorting.HasSorter 28 110 := vv_step 27 105 110 (by decide) no_27

/-- 115 comparators do not sort 29 values. -/
private theorem no_29 : ¬ _root_.Sorting.HasSorter 29 115 := vv_step 28 110 115 (by decide) no_28

/-- 120 comparators do not sort 30 values. -/
private theorem no_30 : ¬ _root_.Sorting.HasSorter 30 120 := vv_step 29 115 120 (by decide) no_29

/-- 125 comparators do not sort 31 values. -/
private theorem no_31 : ¬ _root_.Sorting.HasSorter 31 125 := vv_step 30 120 125 (by decide) no_30

/-- 130 comparators do not sort 32 values. -/
private theorem no_32 : ¬ _root_.Sorting.HasSorter 32 130 := vv_step 31 125 130 (by decide) no_31

/-- `S(9) ≥ 23`. -/
theorem size_9 : LeapsInBounds.SortingNetwork.SizeLowerBound 9 23 :=
  (_root_.Bridge.lower_iff 9 22).mp no_9

/-- `S(10) ≥ 27`. -/
theorem size_10 : LeapsInBounds.SortingNetwork.SizeLowerBound 10 27 :=
  (_root_.Bridge.lower_iff 10 26).mp no_10

/-- `S(11) ≥ 31`. -/
theorem size_11 : LeapsInBounds.SortingNetwork.SizeLowerBound 11 31 :=
  (_root_.Bridge.lower_iff 11 30).mp no_11

/-- `S(12) ≥ 35`. -/
theorem size_12 : LeapsInBounds.SortingNetwork.SizeLowerBound 12 35 :=
  (_root_.Bridge.lower_iff 12 34).mp no_12

/-- `S(13) ≥ 39`. -/
theorem size_13 : LeapsInBounds.SortingNetwork.SizeLowerBound 13 39 :=
  (_root_.Bridge.lower_iff 13 38).mp no_13

/-- `S(14) ≥ 43`. -/
theorem size_14 : LeapsInBounds.SortingNetwork.SizeLowerBound 14 43 :=
  (_root_.Bridge.lower_iff 14 42).mp no_14

/-- `S(15) ≥ 47`. -/
theorem size_15 : LeapsInBounds.SortingNetwork.SizeLowerBound 15 47 :=
  (_root_.Bridge.lower_iff 15 46).mp no_15

/-- `S(16) ≥ 51`. -/
theorem size_16 : LeapsInBounds.SortingNetwork.SizeLowerBound 16 51 :=
  (_root_.Bridge.lower_iff 16 50).mp no_16

/-- `S(17) ≥ 56`. -/
theorem size_17 : LeapsInBounds.SortingNetwork.SizeLowerBound 17 56 :=
  (_root_.Bridge.lower_iff 17 55).mp no_17

/-- `S(18) ≥ 61`. -/
theorem size_18 : LeapsInBounds.SortingNetwork.SizeLowerBound 18 61 :=
  (_root_.Bridge.lower_iff 18 60).mp no_18

/-- `S(19) ≥ 66`. -/
theorem size_19 : LeapsInBounds.SortingNetwork.SizeLowerBound 19 66 :=
  (_root_.Bridge.lower_iff 19 65).mp no_19

/-- `S(20) ≥ 71`. -/
theorem size_20 : LeapsInBounds.SortingNetwork.SizeLowerBound 20 71 :=
  (_root_.Bridge.lower_iff 20 70).mp no_20

/-- `S(21) ≥ 76`. -/
theorem size_21 : LeapsInBounds.SortingNetwork.SizeLowerBound 21 76 :=
  (_root_.Bridge.lower_iff 21 75).mp no_21

/-- `S(22) ≥ 81`. -/
theorem size_22 : LeapsInBounds.SortingNetwork.SizeLowerBound 22 81 :=
  (_root_.Bridge.lower_iff 22 80).mp no_22

/-- `S(23) ≥ 86`. -/
theorem size_23 : LeapsInBounds.SortingNetwork.SizeLowerBound 23 86 :=
  (_root_.Bridge.lower_iff 23 85).mp no_23

/-- `S(24) ≥ 91`. -/
theorem size_24 : LeapsInBounds.SortingNetwork.SizeLowerBound 24 91 :=
  (_root_.Bridge.lower_iff 24 90).mp no_24

/-- `S(25) ≥ 96`. -/
theorem size_25 : LeapsInBounds.SortingNetwork.SizeLowerBound 25 96 :=
  (_root_.Bridge.lower_iff 25 95).mp no_25

/-- `S(26) ≥ 101`. -/
theorem size_26 : LeapsInBounds.SortingNetwork.SizeLowerBound 26 101 :=
  (_root_.Bridge.lower_iff 26 100).mp no_26

/-- `S(27) ≥ 106`. -/
theorem size_27 : LeapsInBounds.SortingNetwork.SizeLowerBound 27 106 :=
  (_root_.Bridge.lower_iff 27 105).mp no_27

/-- `S(28) ≥ 111`. -/
theorem size_28 : LeapsInBounds.SortingNetwork.SizeLowerBound 28 111 :=
  (_root_.Bridge.lower_iff 28 110).mp no_28

/-- `S(29) ≥ 116`. -/
theorem size_29 : LeapsInBounds.SortingNetwork.SizeLowerBound 29 116 :=
  (_root_.Bridge.lower_iff 29 115).mp no_29

/-- `S(30) ≥ 121`. -/
theorem size_30 : LeapsInBounds.SortingNetwork.SizeLowerBound 30 121 :=
  (_root_.Bridge.lower_iff 30 120).mp no_30

/-- `S(31) ≥ 126`. -/
theorem size_31 : LeapsInBounds.SortingNetwork.SizeLowerBound 31 126 :=
  (_root_.Bridge.lower_iff 31 125).mp no_31

/-- `S(32) ≥ 131`. -/
theorem size_32 : LeapsInBounds.SortingNetwork.SizeLowerBound 32 131 :=
  (_root_.Bridge.lower_iff 32 130).mp no_32

end LeapsInBounds.Proofs.SortingNetworkSearch
