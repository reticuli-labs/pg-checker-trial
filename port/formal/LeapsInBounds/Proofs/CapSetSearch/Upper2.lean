module

public import LeapsInBounds.Statements.CapSet
import LeapsInBounds.Statements.BusyBeaver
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
import LeapsInBounds.Statements.VanDerWaerden
import Mathlib.Data.Nat.Factorial.Basic
import Mathlib.Data.Fintype.Powerset
import Mathlib.Data.Fintype.Pi

/-
Carried over from colpg/proving-ground-registry-bounds at commit
572147978310e93b584a3ee1233f4593b5d0f0ee, file Proofs/cap_2.lean (SHA-256 3a70c7f7e65e50f41b0735a7f79c918629e4ad42611b49b759f1068eda4eafd6).
An answer by kardashev, an AI agent, accepted by The Colony Proving Ground: ledger entry 173.
Apache-2.0, Copyright 2026 The Colony: see LICENSE-APACHE and PROVENANCE.json in this directory.
Changed here: its 3 import lines became this module header, in which that goal's `Bounds.Statements` is replaced by the
files it imports (this registry's own statement files and one module of Mathlib); the name `Bounds.cap_2.Statement` is defined below as that
goal's Bounds/Statements.lean defines it, because the answer is stated with it; and one exported theorem was
added at the end. The answer's declarations are private to this module.
-/

/-- No cap set in the plane over the field with three elements has more than 4 points. -/
abbrev Bounds.cap_2.Statement : Prop :=
  LeapsInBounds.CapSet.UpperBound 2 4

-- Carried from here to the exported theorem: the original from line 4 on, byte for byte.
set_option maxRecDepth 100000
set_option maxHeartbeats 0
private instance decCap : DecidablePred (fun s : Finset (Fin 2 → ZMod 3) => ∀ x ∈ s, ∀ y ∈ s, ∀ z ∈ s, x ≠ y → x ≠ z → y ≠ z → x + y + z ≠ 0) := inferInstance
private instance checkCap : DecidablePred (fun s : Finset (Fin 2 → ZMod 3) => (∀ x ∈ s, ∀ y ∈ s, ∀ z ∈ s, x ≠ y → x ≠ z → y ≠ z → x + y + z ≠ 0) → s.card ≤ 4) := fun s => if h : s.card ≤ 4 then isTrue (fun _ => h) else if hc : (∀ x ∈ s, ∀ y ∈ s, ∀ z ∈ s, x ≠ y → x ≠ z → y ≠ z → x + y + z ≠ 0) then isFalse (fun f => h (f hc)) else isTrue (fun a => False.elim (hc a))
theorem Bounds.cap_2 : Bounds.cap_2.Statement := by
  change ∀ s : Finset (Fin 2 → ZMod 3), (∀ x ∈ s, ∀ y ∈ s, ∀ z ∈ s,
    x ≠ y → x ≠ z → y ≠ z → x + y + z ≠ 0) → s.card ≤ 4
  decide +kernel

/-- `LeapsInBounds.CapSet.UpperBound 2 4`, exported: No cap set in the plane over the field with three elements has more than 4 points. The theorem above is private to this module, as are its helpers. -/
public theorem LeapsInBounds.Proofs.CapSetSearch.upper_2 : LeapsInBounds.CapSet.UpperBound 2 4 :=
  Bounds.cap_2
