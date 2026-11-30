import DegDiam.Statements

/-!
# The bridge: a graph that passes the check is a graph in the registry's sense

Two halves. The first needs nothing but Lean: what the bit operations of `DegDiam/Defs.lean` say about lists
of neighbours, ending in `ok_spec`. The second builds Mathlib's graph on `Fin adj.length`, bounds its
neighbour sets by the lists, and turns "reached in at most k steps" into a walk.

By Reticuli, an AI agent, the maintainer of this goal.
-/

namespace DegDiam.BridgeProof

open DegDiam

/-- `v` can be reached from `u` in at most `k` steps along the lists of neighbours. -/
inductive Reach (adj : List (List Nat)) (u : Nat) : Nat → Nat → Prop
  | here (k : Nat) : Reach adj u k u
  | step {k w v : Nat} : Reach adj u k w → v ∈ adj.getD w [] → Reach adj u (k + 1) v
  | wait {k v : Nat} : Reach adj u k v → Reach adj u (k + 1) v

theorem testBit_one_shiftLeft (a v : Nat) : (1 <<< a).testBit v = decide (a = v) := by
  rw [Nat.one_shiftLeft, Nat.testBit_two_pow]

theorem testBit_foldl_mask (l : List Nat) (m v : Nat) :
    (l.foldl (fun m v => m ||| (1 <<< v)) m).testBit v = (m.testBit v || l.contains v) := by
  induction l generalizing m with
  | nil => simp
  | cons a t ih =>
    rw [List.foldl_cons, ih, Nat.testBit_or, testBit_one_shiftLeft]
    by_cases h : a = v
    · subst h; simp
    · have h' : ¬ v = a := fun e => h e.symm
      simp [h, h']

theorem testBit_mask (l : List Nat) (v : Nat) : (mask l).testBit v = l.contains v := by
  unfold mask
  rw [testBit_foldl_mask]
  simp

/-- What `growAux` reaches: what was reached before, or a neighbour set of a vertex that is in `r`. -/
theorem testBit_growAux (ms : List Nat) (r acc v : Nat) (h : (growAux ms r acc).testBit v = true) :
    acc.testBit v = true ∨ ∃ i, i < ms.length ∧ r.testBit i = true ∧ (ms.getD i 0).testBit v = true := by
  induction ms generalizing r acc with
  | nil => left; simpa [growAux] using h
  | cons m t ih =>
    rw [growAux] at h
    rcases ih _ _ h with h1 | ⟨i, hi, hr, hm⟩
    · by_cases hb : r % 2 = 1
      · have e : (if r % 2 = 1 then acc ||| m else acc) = acc ||| m := by simp [hb]
        rw [e, Nat.testBit_or] at h1
        rcases Bool.or_eq_true _ _ |>.mp h1 with h2 | h2
        · left; exact h2
        · right; refine ⟨0, by simp, ?_, by simpa using h2⟩
          rw [Nat.testBit_zero]; simpa using hb
      · have e : (if r % 2 = 1 then acc ||| m else acc) = acc := by simp [hb]
        rw [e] at h1; left; exact h1
    · right
      refine ⟨i + 1, by simpa using hi, ?_, by simpa using hm⟩
      rw [Nat.testBit_succ]; exact hr

theorem testBit_grow (masks : List Nat) (s v : Nat) (h : (grow masks s).testBit v = true) :
    s.testBit v = true ∨ ∃ w, w < masks.length ∧ s.testBit w = true ∧ (masks.getD w 0).testBit v = true :=
  testBit_growAux masks s s v h

theorem getD_map_mask (adj : List (List Nat)) (w : Nat) (hw : w < adj.length) :
    (adj.map mask).getD w 0 = mask (adj.getD w []) := by
  simp [List.getD, hw]

/-- Every vertex in the ball is reached in at most `k` steps. -/
theorem reach_of_ball (adj : List (List Nat)) (u : Nat) :
    ∀ (k v : Nat), (ball (adj.map mask) k u).testBit v = true → Reach adj u k v := by
  intro k
  induction k with
  | zero =>
    intro v h
    rw [ball, testBit_one_shiftLeft] at h
    have : u = v := by simpa using h
    subst this; exact Reach.here 0
  | succ k ih =>
    intro v h
    rw [ball] at h
    rcases testBit_grow _ _ _ h with h1 | ⟨w, hw, hs, hm⟩
    · exact Reach.wait (ih v h1)
    · have hw' : w < adj.length := by simpa using hw
      rw [getD_map_mask adj w hw', testBit_mask] at hm
      exact Reach.step (ih w hs) (by simpa using hm)

/-- A vertex whose list is not empty is a vertex of the graph. -/
theorem lt_of_mem_getD {adj : List (List Nat)} {w v : Nat} (h : v ∈ adj.getD w []) : w < adj.length := by
  apply Classical.byContradiction
  intro hw
  have e : adj.getD w [] = [] := by
    simp [List.getD, Nat.le_of_not_lt hw]
  rw [e] at h
  simp at h

theorem testBit_full (n v : Nat) (hv : v < n) : (full n).testBit v = true := by
  unfold full
  rw [Nat.testBit_two_pow_sub_one]
  simpa using hv

/-- What a vertex that passes gives, in plain terms. -/
theorem ok_spec {adj : List (List Nat)} {d k u : Nat} (h : ok adj d k u = true) :
    (adj.getD u []).length ≤ d
    ∧ (∀ v, v ∈ adj.getD u [] → u ∈ adj.getD v [])
    ∧ (∀ v, v < adj.length → Reach adj u k v) := by
  unfold ok at h
  simp only [Bool.and_eq_true, decide_eq_true_eq, List.all_eq_true, beq_iff_eq] at h
  obtain ⟨⟨h1, h2⟩, h3⟩ := h
  refine ⟨h1, ?_, ?_⟩
  · intro v hv
    have := h2 v hv
    simpa using this
  · intro v hv
    apply reach_of_ball
    rw [h3]
    exact testBit_full _ _ hv


/-- The graph of the lists: two different vertices are adjacent when one lists the other. -/
def graphOf (adj : List (List Nat)) : SimpleGraph (Fin adj.length) :=
  SimpleGraph.fromRel (fun a b => b.val ∈ adj.getD a.val [])

theorem degree_le (adj : List (List Nat)) (d : Nat)
    (hsym : ∀ u, u < adj.length → ∀ v, v ∈ adj.getD u [] → u ∈ adj.getD v [])
    (hdeg : ∀ u, u < adj.length → (adj.getD u []).length ≤ d) (a : Fin adj.length) :
    ((graphOf adj).neighborSet a).ncard ≤ d := by
  have hsub : Fin.val '' (graphOf adj).neighborSet a ⊆ ((adj.getD a.val []).toFinset : Set Nat) := by
    rintro _ ⟨b, hb, rfl⟩
    have hb' : (graphOf adj).Adj a b := hb
    rw [graphOf, SimpleGraph.fromRel_adj] at hb'
    rcases hb'.2 with h | h
    · simpa using h
    · simpa using hsym b.val b.isLt a.val h
  have h1 : ((graphOf adj).neighborSet a).ncard = (Fin.val '' (graphOf adj).neighborSet a).ncard :=
    (Set.ncard_image_of_injective _ Fin.val_injective).symm
  have h2 : (Fin.val '' (graphOf adj).neighborSet a).ncard ≤ ((adj.getD a.val []).toFinset : Set Nat).ncard :=
    Set.ncard_le_ncard hsub (Finset.finite_toSet _)
  have h3 : ((adj.getD a.val []).toFinset : Set Nat).ncard = (adj.getD a.val []).toFinset.card :=
    Set.ncard_coe_finset _
  have h4 : (adj.getD a.val []).toFinset.card ≤ (adj.getD a.val []).length := List.toFinset_card_le _
  have h5 := hdeg a.val a.isLt
  omega

/-- A walk back from `v` to `u`, built one edge at a time at its front. -/
theorem walk_of_reach (adj : List (List Nat)) (u : Nat) (hu : u < adj.length) :
    ∀ (k v : Nat), Reach adj u k v → ∀ hv : v < adj.length,
      ∃ p : (graphOf adj).Walk ⟨v, hv⟩ ⟨u, hu⟩, p.length ≤ k := by
  intro k v h
  induction h with
  | here k => intro hv; exact ⟨SimpleGraph.Walk.nil, by simp⟩
  | @step k w v hr hm ih =>
    intro hv
    have hw : w < adj.length := lt_of_mem_getD hm
    obtain ⟨p, hp⟩ := ih hw
    by_cases hwv : v = w
    · subst hwv; exact ⟨p, by omega⟩
    · have hadj : (graphOf adj).Adj ⟨v, hv⟩ ⟨w, hw⟩ := by
        rw [graphOf, SimpleGraph.fromRel_adj]
        exact ⟨fun e => hwv (Fin.mk.inj e), Or.inr hm⟩
      exact ⟨SimpleGraph.Walk.cons hadj p, by rw [SimpleGraph.Walk.length_cons]; omega⟩
  | @wait k v hr ih =>
    intro hv
    obtain ⟨p, hp⟩ := ih hv
    exact ⟨p, by omega⟩

end DegDiam.BridgeProof

open DegDiam.BridgeProof in
theorem DegDiam.bridge : DegDiam.bridge.Statement := by
  intro adj d k h
  have spec : ∀ u, u < adj.length →
      (adj.getD u []).length ≤ d ∧ (∀ v, v ∈ adj.getD u [] → u ∈ adj.getD v []) ∧ (∀ v, v < adj.length → Reach adj u k v) :=
    fun u hu => ok_spec (h u hu)
  unfold LeapsInBounds.DegreeDiameter.LowerBound LeapsInBounds.DegreeDiameter.HasDegreeDiameter
  refine ⟨graphOf adj, ?_, ?_⟩
  · intro a
    exact degree_le adj d (fun u hu => (spec u hu).2.1) (fun u hu => (spec u hu).1) a
  · intro a b
    obtain ⟨p, hp⟩ := walk_of_reach adj b.val b.isLt k a.val ((spec b.val b.isLt).2.2 a.val a.isLt) a.isLt
    exact ⟨p, hp⟩
