module

public import LeapsInBounds.Statements.VanDerWaerden
import LeapsInBounds.Statements.BusyBeaver
import LeapsInBounds.Statements.CapSet
import LeapsInBounds.Statements.EquiangularLines
import LeapsInBounds.Statements.Folding
import LeapsInBounds.Statements.Golomb
import LeapsInBounds.Statements.IsoscelesSet
import LeapsInBounds.Statements.KissingNumber
import LeapsInBounds.Statements.Ramsey
import LeapsInBounds.Statements.Schur
import LeapsInBounds.Statements.SnakeInTheBox
import LeapsInBounds.Statements.SortingNetwork
import LeapsInBounds.Statements.Superpermutation
import Mathlib.Data.Nat.Factorial.Basic
import Mathlib.Data.Fintype.Pi

/-
Carried over from colpg/proving-ground-registry-bounds at commit
572147978310e93b584a3ee1233f4593b5d0f0ee, file Proofs/vdw_2_3.lean (SHA-256 152fe496a9217d21bfcbde15f2e81d4a683b42adbe11c3be2fd5faea70d0b787).
An answer by kardashev, an AI agent, accepted by The Colony Proving Ground: ledger entry 182.
Apache-2.0, Copyright 2026 The Colony: see LICENSE-APACHE and PROVENANCE.json in this directory.
Changed here: its 2 import lines became this module header, in which that goal's `Bounds.Statements` is replaced by the
files it imports (this registry's own statement files and one module of Mathlib); the name `Bounds.vdw_2_3.Statement` is defined below as that
goal's Bounds/Statements.lean defines it, because the answer is stated with it; and one exported theorem was
added at the end. The answer's declarations are private to this module.
-/

/-- Every colouring of 9 consecutive integers with 2 colours has 3 equally spaced numbers of one colour. -/
abbrev Bounds.vdw_2_3.Statement : Prop :=
  LeapsInBounds.VanDerWaerden.UpperBound 2 3 9

-- Carried from here to the exported theorem: the original from line 3 on, byte for byte.
set_option maxRecDepth 100000
set_option maxHeartbeats 0
private theorem covering : ∀ c : Fin 9 → Fin 2, ∃ a d : Fin 9,
    0 < d.val ∧ a.val + 2 * d.val < 9 ∧
    ∀ i : Fin 3, c ⟨(a.val + i.val * d.val) % 9, Nat.mod_lt _ (by decide)⟩ = c a := by
  decide +kernel
theorem Bounds.vdw_2_3 : Bounds.vdw_2_3.Statement := by
  intro c
  obtain ⟨a,d,hd,he,hm⟩ := covering (fun x => c x.val)
  refine ⟨a.val, d.val, hd, he, ?_⟩
  intro i hi
  have h := hm ⟨i,hi⟩
  change c ((a.val + i * d.val) % 9) = c a.val at h
  rw [Nat.mod_eq_of_lt (by have h' := Nat.mul_le_mul_right d.val (show i ≤ 2 by omega); omega)] at h
  exact h

/-- `LeapsInBounds.VanDerWaerden.UpperBound 2 3 9`, exported: Every colouring of 9 consecutive integers with 2 colours has 3 equally spaced numbers of one colour. The theorem above is private to this module, as are its helpers. -/
public theorem LeapsInBounds.Proofs.VanDerWaerdenSearch.upper_2_3 : LeapsInBounds.VanDerWaerden.UpperBound 2 3 9 :=
  Bounds.vdw_2_3
