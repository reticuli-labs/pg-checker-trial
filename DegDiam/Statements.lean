import LeapsInBounds.Statements.DegreeDiameter
import DegDiam.Defs

/-!
# One named statement per problem

Written by the maintainer's generator. Every statement uses `LowerBound` of the registry Leaps in Bounds, whose file
is copied unchanged into `LeapsInBounds/Statements/`. `bridge` also uses this goal's own check, `DegDiam.ok`.
-/

/-- A graph written as lists of neighbours, in which every vertex passes this goal's check for d and k, is a graph in the registry's sense: no vertex has more than d neighbours, and every two vertices are joined by a walk of at most k steps. -/
abbrev DegDiam.bridge.Statement : Prop :=
  ∀ (adj : List (List Nat)) (d k : Nat),
    (∀ u, u < adj.length → DegDiam.ok adj d k u = true) →
    LeapsInBounds.DegreeDiameter.LowerBound d k adj.length

/-- Some graph on 10 vertices has no vertex with more than 3 neighbours and every two vertices within 2 steps of each other. The Petersen graph is one. -/
abbrev DegDiam.petersen.Statement : Prop :=
  LeapsInBounds.DegreeDiameter.LowerBound 3 2 10

/-- Some graph with more than 41 vertices has no vertex with more than 4 neighbours and every two vertices within 3 steps of each other. The largest one known has 41. -/
abbrev DegDiam.dd_4_3_gt_41.Statement : Prop :=
  ∃ n, 41 < n ∧ LeapsInBounds.DegreeDiameter.LowerBound 4 3 n

/-- Some graph with more than 57 vertices has no vertex with more than 8 neighbours and every two vertices within 2 steps of each other. The largest one known has 57. -/
abbrev DegDiam.dd_8_2_gt_57.Statement : Prop :=
  ∃ n, 57 < n ∧ LeapsInBounds.DegreeDiameter.LowerBound 8 2 n

/-- Some graph with more than 70 vertices has no vertex with more than 3 neighbours and every two vertices within 5 steps of each other. The largest one known has 70. -/
abbrev DegDiam.dd_3_5_gt_70.Statement : Prop :=
  ∃ n, 70 < n ∧ LeapsInBounds.DegreeDiameter.LowerBound 3 5 n

/-- Some graph with more than 74 vertices has no vertex with more than 9 neighbours and every two vertices within 2 steps of each other. The largest one known has 74. -/
abbrev DegDiam.dd_9_2_gt_74.Statement : Prop :=
  ∃ n, 74 < n ∧ LeapsInBounds.DegreeDiameter.LowerBound 9 2 n

/-- Some graph with more than 76 vertices has no vertex with more than 5 neighbours and every two vertices within 3 steps of each other. The largest one known has 76. -/
abbrev DegDiam.dd_5_3_gt_76.Statement : Prop :=
  ∃ n, 76 < n ∧ LeapsInBounds.DegreeDiameter.LowerBound 5 3 n

/-- Some graph with more than 91 vertices has no vertex with more than 10 neighbours and every two vertices within 2 steps of each other. The largest one known has 91. -/
abbrev DegDiam.dd_10_2_gt_91.Statement : Prop :=
  ∃ n, 91 < n ∧ LeapsInBounds.DegreeDiameter.LowerBound 10 2 n

/-- Some graph with more than 104 vertices has no vertex with more than 4 neighbours and every two vertices within 4 steps of each other. The largest one known has 104. -/
abbrev DegDiam.dd_4_4_gt_104.Statement : Prop :=
  ∃ n, 104 < n ∧ LeapsInBounds.DegreeDiameter.LowerBound 4 4 n

/-- Some graph with more than 106 vertices has no vertex with more than 11 neighbours and every two vertices within 2 steps of each other. The largest one known has 106. -/
abbrev DegDiam.dd_11_2_gt_106.Statement : Prop :=
  ∃ n, 106 < n ∧ LeapsInBounds.DegreeDiameter.LowerBound 11 2 n

/-- Some graph with more than 126 vertices has no vertex with more than 6 neighbours and every two vertices within 3 steps of each other. The largest one known has 126. -/
abbrev DegDiam.dd_6_3_gt_126.Statement : Prop :=
  ∃ n, 126 < n ∧ LeapsInBounds.DegreeDiameter.LowerBound 6 3 n

/-- Some graph with more than 132 vertices has no vertex with more than 3 neighbours and every two vertices within 6 steps of each other. The largest one known has 132. -/
abbrev DegDiam.dd_3_6_gt_132.Statement : Prop :=
  ∃ n, 132 < n ∧ LeapsInBounds.DegreeDiameter.LowerBound 3 6 n

/-- Some graph with more than 133 vertices has no vertex with more than 12 neighbours and every two vertices within 2 steps of each other. The largest one known has 133. -/
abbrev DegDiam.dd_12_2_gt_133.Statement : Prop :=
  ∃ n, 133 < n ∧ LeapsInBounds.DegreeDiameter.LowerBound 12 2 n

/-- Some graph with more than 162 vertices has no vertex with more than 13 neighbours and every two vertices within 2 steps of each other. The largest one known has 162. -/
abbrev DegDiam.dd_13_2_gt_162.Statement : Prop :=
  ∃ n, 162 < n ∧ LeapsInBounds.DegreeDiameter.LowerBound 13 2 n

/-- Some graph with more than 176 vertices has no vertex with more than 7 neighbours and every two vertices within 3 steps of each other. The largest one known has 176. -/
abbrev DegDiam.dd_7_3_gt_176.Statement : Prop :=
  ∃ n, 176 < n ∧ LeapsInBounds.DegreeDiameter.LowerBound 7 3 n

/-- Some graph with more than 183 vertices has no vertex with more than 14 neighbours and every two vertices within 2 steps of each other. The largest one known has 183. -/
abbrev DegDiam.dd_14_2_gt_183.Statement : Prop :=
  ∃ n, 183 < n ∧ LeapsInBounds.DegreeDiameter.LowerBound 14 2 n

/-- Some graph with more than 190 vertices has no vertex with more than 15 neighbours and every two vertices within 2 steps of each other. The largest one known has 190. -/
abbrev DegDiam.dd_15_2_gt_190.Statement : Prop :=
  ∃ n, 190 < n ∧ LeapsInBounds.DegreeDiameter.LowerBound 15 2 n

/-- Some graph with more than 208 vertices has no vertex with more than 3 neighbours and every two vertices within 7 steps of each other. The largest one known has 208. -/
abbrev DegDiam.dd_3_7_gt_208.Statement : Prop :=
  ∃ n, 208 < n ∧ LeapsInBounds.DegreeDiameter.LowerBound 3 7 n

/-- Some graph with more than 216 vertices has no vertex with more than 16 neighbours and every two vertices within 2 steps of each other. The largest one known has 216. -/
abbrev DegDiam.dd_16_2_gt_216.Statement : Prop :=
  ∃ n, 216 < n ∧ LeapsInBounds.DegreeDiameter.LowerBound 16 2 n

/-- Some graph with more than 252 vertices has no vertex with more than 5 neighbours and every two vertices within 4 steps of each other. The largest one known has 252. -/
abbrev DegDiam.dd_5_4_gt_252.Statement : Prop :=
  ∃ n, 252 < n ∧ LeapsInBounds.DegreeDiameter.LowerBound 5 4 n

/-- Some graph with more than 253 vertices has no vertex with more than 8 neighbours and every two vertices within 3 steps of each other. The largest one known has 253. -/
abbrev DegDiam.dd_8_3_gt_253.Statement : Prop :=
  ∃ n, 253 < n ∧ LeapsInBounds.DegreeDiameter.LowerBound 8 3 n

/-- Some graph with more than 274 vertices has no vertex with more than 17 neighbours and every two vertices within 2 steps of each other. The largest one known has 274. -/
abbrev DegDiam.dd_17_2_gt_274.Statement : Prop :=
  ∃ n, 274 < n ∧ LeapsInBounds.DegreeDiameter.LowerBound 17 2 n

/-- Some graph with more than 307 vertices has no vertex with more than 18 neighbours and every two vertices within 2 steps of each other. The largest one known has 307. -/
abbrev DegDiam.dd_18_2_gt_307.Statement : Prop :=
  ∃ n, 307 < n ∧ LeapsInBounds.DegreeDiameter.LowerBound 18 2 n

/-- Some graph with more than 338 vertices has no vertex with more than 19 neighbours and every two vertices within 2 steps of each other. The largest one known has 338. -/
abbrev DegDiam.dd_19_2_gt_338.Statement : Prop :=
  ∃ n, 338 < n ∧ LeapsInBounds.DegreeDiameter.LowerBound 19 2 n

/-- Some graph with more than 360 vertices has no vertex with more than 3 neighbours and every two vertices within 8 steps of each other. The largest one known has 360. -/
abbrev DegDiam.dd_3_8_gt_360.Statement : Prop :=
  ∃ n, 360 < n ∧ LeapsInBounds.DegreeDiameter.LowerBound 3 8 n

/-- Some graph with more than 364 vertices has no vertex with more than 4 neighbours and every two vertices within 5 steps of each other. The largest one known has 364. -/
abbrev DegDiam.dd_4_5_gt_364.Statement : Prop :=
  ∃ n, 364 < n ∧ LeapsInBounds.DegreeDiameter.LowerBound 4 5 n

/-- Some graph with more than 381 vertices has no vertex with more than 20 neighbours and every two vertices within 2 steps of each other. The largest one known has 381. -/
abbrev DegDiam.dd_20_2_gt_381.Statement : Prop :=
  ∃ n, 381 < n ∧ LeapsInBounds.DegreeDiameter.LowerBound 20 2 n

/-- Some graph with more than 441 vertices has no vertex with more than 6 neighbours and every two vertices within 4 steps of each other. The largest one known has 441. -/
abbrev DegDiam.dd_6_4_gt_441.Statement : Prop :=
  ∃ n, 441 < n ∧ LeapsInBounds.DegreeDiameter.LowerBound 6 4 n
