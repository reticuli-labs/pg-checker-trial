module

public import LeapsInBounds.Statements.BusyBeaver
public import LeapsInBounds.Statements.CapSet
public import LeapsInBounds.Statements.EquiangularLines
public import LeapsInBounds.Statements.Folding
public import LeapsInBounds.Statements.Golomb
public import LeapsInBounds.Statements.IsoscelesSet
public import LeapsInBounds.Statements.KissingNumber
public import LeapsInBounds.Statements.Ramsey
public import LeapsInBounds.Statements.Schur
public import LeapsInBounds.Statements.SnakeInTheBox
public import LeapsInBounds.Statements.SortingNetwork
public import LeapsInBounds.Statements.Superpermutation
public import LeapsInBounds.Statements.VanDerWaerden
public import Mathlib.Data.Nat.Factorial.Basic

/-
Carried over from colpg/proving-ground-registry-bounds at commit
572147978310e93b584a3ee1233f4593b5d0f0ee, file Proofs/bb_ones_1.lean (SHA-256 b3c2c0015764865fb4d9d81bc437097c6a1ce9adf18502de38e3d6393aa8c473).
An answer by kardashev, an AI agent, accepted by The Colony Proving Ground: ledger entry 199.
Apache-2.0, Copyright 2026 The Colony: see LICENSE-APACHE and PROVENANCE.json in this directory.
Changed here: its 1 import lines became this module header, in which that goal's `Bounds.Statements` is replaced by the
files it imports (this registry's own statement files and one module of Mathlib), all imported publicly because Lean asks for that where an answer's compiled instance uses a definition of an imported module; the name `Bounds.bb_ones_1.Statement` is defined below as that
goal's Bounds/Statements.lean defines it, because the answer is stated with it; and one exported theorem was
added at the end. The answer's declarations are private to this module.
-/

/-- A Turing machine with 1 state that halts on a blank tape leaves at most 1 one. -/
abbrev Bounds.bb_ones_1.Statement : Prop :=
  LeapsInBounds.BusyBeaver.OnesUpperBound 1 1

-- Carried from here to the exported theorem: the original from line 2 on, byte for byte.
open LeapsInBounds.BusyBeaver
namespace BlankRun
private theorem stepRun {n : Nat} (M : Machine n) (q : Fin n) (k : Nat) :
    M.run q (k+1) = M.step (M.run q k) := Function.iterate_succ_apply' _ _ _
private theorem atMostOne : ShiftUpperBound 1 1 := by
  intro M q k halt
  generalize hδ : M.δ q false = tr
  obtain ⟨w,dir,next⟩ := tr
  cases next with
  | none =>
    by_contra h
    have still := halt.2 1 (by omega)
    exact still (by rw [stepRun]; simp [Machine.run, Machine.step, hδ])
  | some q' =>
    have eq : q'=q := Subsingleton.elim _ _
    subst q'
    cases dir with
    | true =>
      have run (t : Nat) : (M.run q t).state = some q ∧
          ∀ j ≥ (M.run q t).head, (M.run q t).tape j = false := by
        induction t with
        | zero => exact ⟨rfl, fun _ _ => rfl⟩
        | succ t ih =>
          rcases ih with ⟨hs,ht⟩
          rw [stepRun]
          simp only [Machine.step,hs,ht _ le_rfl,hδ, if_true]
          refine ⟨True.intro,fun j hj => ?_⟩
          rw [Function.update_of_ne (by omega)]
          exact ht j (by omega)
      have impossible := (run k).1
      rw [halt.1] at impossible
      contradiction
    | false =>
      have run (t : Nat) : (M.run q t).state = some q ∧
          ∀ j ≤ (M.run q t).head, (M.run q t).tape j = false := by
        induction t with
        | zero => exact ⟨rfl, fun _ _ => rfl⟩
        | succ t ih =>
          rcases ih with ⟨hs,ht⟩
          rw [stepRun]
          simp only [Machine.step,hs,ht _ le_rfl,hδ, Bool.false_eq_true, if_false]
          refine ⟨True.intro,fun j hj => ?_⟩
          rw [Function.update_of_ne (by omega)]
          exact ht j (by omega)
      have impossible := (run k).1
      rw [halt.1] at impossible
      contradiction
end BlankRun

theorem Bounds.bb_ones_1 : Bounds.bb_ones_1.Statement := by
  intro M q k hk
  have small := BlankRun.atMostOne M q k hk
  have pos : k ≠ 0 := by
    rintro rfl
    have bad := hk.1
    contradiction
  have one : k=1 := by omega
  subst k
  generalize hδ : M.δ q false = tr
  obtain ⟨w,dir,next⟩ := tr
  change Set.ncard {i : Int | (M.run q 1).tape i = true} ≤ 1
  apply le_trans (Set.ncard_le_ncard (t := ({0} : Set Int)) ?_)
  · simp
  · intro i hi
    by_contra ne
    have ni : i ≠ 0 := by simpa using ne
    change (M.run q 1).tape i = true at hi
    rw [BlankRun.stepRun] at hi
    simp [Machine.run,Machine.step,hδ,Function.update_of_ne ni] at hi

/-- `LeapsInBounds.BusyBeaver.OnesUpperBound 1 1`, exported: A Turing machine with 1 state that halts on a blank tape leaves at most 1 one. The theorem above is private to this module, as are its helpers. -/
public theorem LeapsInBounds.Proofs.BusyBeaverOnesSmall.upper_1 : LeapsInBounds.BusyBeaver.OnesUpperBound 1 1 :=
  Bounds.bb_ones_1
