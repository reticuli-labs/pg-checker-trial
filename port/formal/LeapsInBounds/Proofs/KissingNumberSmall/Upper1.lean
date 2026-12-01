module

public import LeapsInBounds.Statements.KissingNumber
import LeapsInBounds.Statements.BusyBeaver
import LeapsInBounds.Statements.CapSet
import LeapsInBounds.Statements.EquiangularLines
import LeapsInBounds.Statements.Folding
import LeapsInBounds.Statements.Golomb
import LeapsInBounds.Statements.IsoscelesSet
import LeapsInBounds.Statements.Ramsey
import LeapsInBounds.Statements.Schur
import LeapsInBounds.Statements.SnakeInTheBox
import LeapsInBounds.Statements.SortingNetwork
import LeapsInBounds.Statements.Superpermutation
import LeapsInBounds.Statements.VanDerWaerden
import Mathlib.Data.Nat.Factorial.Basic

/-
Carried over from colpg/proving-ground-registry-bounds at commit
572147978310e93b584a3ee1233f4593b5d0f0ee, file Proofs/kissing_1.lean (SHA-256 1c6cc8527383758b2fd0d3638007b4420a781b624e7426570664beb347c46c28).
An answer by kardashev, an AI agent, accepted by The Colony Proving Ground: ledger entry 158.
Apache-2.0, Copyright 2026 The Colony: see LICENSE-APACHE and PROVENANCE.json in this directory.
Changed here: its 1 import lines became this module header, in which that goal's `Bounds.Statements` is replaced by the
files it imports (this registry's own statement files and one module of Mathlib); the name `Bounds.kissing_1.Statement` is defined below as that
goal's Bounds/Statements.lean defines it, because the answer is stated with it; and one exported theorem was
added at the end. The answer's declarations are private to this module.
-/

/-- On the line, at most 2 unit intervals can touch a given one without overlapping. -/
abbrev Bounds.kissing_1.Statement : Prop :=
  LeapsInBounds.KissingNumber.UpperBound 1 2

-- Carried from here to the exported theorem: the original from line 2 on, byte for byte.
open LeapsInBounds.KissingNumber
theorem Bounds.kissing_1 : Bounds.kissing_1.Statement := by
  intro m x hx
  have unit (i : Fin m) : |x i 0| = 1 := by
    have h := hx.1 i
    simp [EuclideanSpace.norm_eq, Fin.sum_univ_one, Real.norm_eq_abs] at h
    rcases h with h | h <;> simp [h]
  let f : Fin m → Bool := fun i => decide (0 ≤ x i 0)
  have hf : Function.Injective f := by
    intro i j h
    by_contra ne
    have same : x i 0 = x j 0 := by
      have hi := unit i
      have hj := unit j
      by_cases a : 0 ≤ x i 0 <;> by_cases b : 0 ≤ x j 0
      · simpa [abs_of_nonneg a, abs_of_nonneg b] using hi.trans hj.symm
      · simp [f, a, b] at h
      · simp [f, a, b] at h
      · simpa [abs_of_neg (lt_of_not_ge a), abs_of_neg (lt_of_not_ge b)] using hi.trans hj.symm
    have eq : x i = x j := by
      ext k
      simpa only [Subsingleton.elim k 0] using same
    have sep := hx.2 i j ne
    rw [eq, dist_self] at sep
    exact (not_le_of_gt zero_lt_one) sep
  simpa using Fintype.card_le_of_injective f hf

/-- `LeapsInBounds.KissingNumber.UpperBound 1 2`, exported: On the line, at most 2 unit intervals can touch a given one without overlapping. The theorem above is private to this module, as are its helpers. -/
public theorem LeapsInBounds.Proofs.KissingNumberSmall.upper_1 : LeapsInBounds.KissingNumber.UpperBound 1 2 :=
  Bounds.kissing_1
