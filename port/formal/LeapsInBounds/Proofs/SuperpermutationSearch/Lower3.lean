module

public import LeapsInBounds.Statements.Superpermutation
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
import LeapsInBounds.Statements.VanDerWaerden
import Mathlib.Data.Nat.Factorial.Basic
import Mathlib.Data.Fintype.Pi
import Mathlib.Data.Fintype.Perm

/-
Carried over from colpg/proving-ground-registry-bounds at commit
572147978310e93b584a3ee1233f4593b5d0f0ee, file Proofs/superperm_3.lean (SHA-256 37960be10d5b33a80310f87c0cf2ff2296b32f65fe2099fdd063fc5ec2a3760d).
An answer by kardashev, an AI agent, accepted by The Colony Proving Ground: ledger entry 163.
Apache-2.0, Copyright 2026 The Colony: see LICENSE-APACHE and PROVENANCE.json in this directory.
Changed here: its 3 import lines became this module header, in which that goal's `Bounds.Statements` is replaced by the
files it imports (this registry's own statement files and one module of Mathlib); the name `Bounds.superperm_3.Statement` is defined below as that
goal's Bounds/Statements.lean defines it, because the answer is stated with it; and one exported theorem was
added at the end. The answer's declarations are private to this module.
-/

/-- Every string that contains each permutation of 3 symbols has length at least 9. -/
abbrev Bounds.superperm_3.Statement : Prop :=
  LeapsInBounds.Superpermutation.LowerBound 3 9

-- Carried from here to the exported theorem: the original from line 4 on, byte for byte.
set_option maxRecDepth 100000
set_option maxHeartbeats 0
open LeapsInBounds.Superpermutation
private theorem fails : ∀ x : Fin 8 → Fin 3, ∃ p : Equiv.Perm (Fin 3),
    ¬ List.ofFn p <:+: List.ofFn x := by decide +kernel
theorem Bounds.superperm_3 : Bounds.superperm_3.Statement := by
  intro s hs
  by_contra h
  have hlen : s.length ≤ 8 := by omega
  let t := s ++ List.replicate (8 - s.length) (0 : Fin 3)
  have ht : t.length = 8 := by simp [t, Nat.add_sub_of_le hlen]
  let x : Fin 8 → Fin 3 := fun i => t.get (i.cast ht.symm)
  have he : List.ofFn x = t := by
    apply List.ext_getElem
    · simp [ht]
    · intro i h₁ h₂
      rw [List.getElem_ofFn]
      rfl
  obtain ⟨p, hp⟩ := fails x
  apply hp
  rw [he]
  exact (hs p).trans (List.infix_append_left ..)

/-- `LeapsInBounds.Superpermutation.LowerBound 3 9`, exported: Every string that contains each permutation of 3 symbols has length at least 9. The theorem above is private to this module, as are its helpers. -/
public theorem LeapsInBounds.Proofs.SuperpermutationSearch.lower_3 : LeapsInBounds.Superpermutation.LowerBound 3 9 :=
  Bounds.superperm_3
