module

public import LeapsInBounds.Statements.Folding
import LeapsInBounds.Statements.BusyBeaver
import LeapsInBounds.Statements.CapSet
import LeapsInBounds.Statements.EquiangularLines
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
import Mathlib.Logic.Equiv.Fin.Basic
import Mathlib.Data.Fintype.Perm

/-
Carried over from colpg/proving-ground-registry-bounds at commit
572147978310e93b584a3ee1233f4593b5d0f0ee, file Proofs/map_2_2.lean (SHA-256 ddd965e12e80902ac48d45bcb5dc24fa25e5433150c0550294b5d681f063b41c).
An answer by kardashev, an AI agent, accepted by The Colony Proving Ground: ledger entry 200.
Apache-2.0, Copyright 2026 The Colony: see LICENSE-APACHE and PROVENANCE.json in this directory.
Changed here: its 3 import lines became this module header, in which that goal's `Bounds.Statements` is replaced by the
files it imports (this registry's own statement files and one module of Mathlib); the name `Bounds.map_2_2.Statement` is defined below as that
goal's Bounds/Statements.lean defines it, because the answer is stated with it; and one exported theorem was
added at the end. The answer's declarations are private to this module.
-/

/-- A map of 2 by 2 cells can be folded in at most 8 ways. -/
abbrev Bounds.map_2_2.Statement : Prop :=
  LeapsInBounds.Folding.UpperBound 2 2 8

-- Carried from here to the exported theorem: the original from line 4 on, byte for byte.

set_option maxHeartbeats 0
set_option maxRecDepth 100000
open LeapsInBounds.Folding
namespace FoldCertificate
private abbrev Cell := Fin 2 × Fin 2
private abbrev Quad := Cell × Cell × Cell × Cell
private def edges : List Quad := [((0, 0), (1, 0), (0, 1), (1, 1)), ((0, 0), (0, 1), (1, 0), (1, 1))]
private def valid (e : Quad) : Prop :=
  let (a,b,c,d) := e
  (b.1.val = a.1.val+1 ∧ b.2=a.2 ∧ d.1.val=c.1.val+1 ∧ d.2=c.2 ∧ a.1.val%2=c.1.val%2) ∨
  (b.2.val = a.2.val+1 ∧ b.1=a.1 ∧ d.2.val=c.2.val+1 ∧ d.1=c.1 ∧ a.2.val%2=c.2.val%2)
private instance (e : Quad) : Decidable (valid e) := by unfold valid; infer_instance
private theorem admissible : ∀ e ∈ edges, valid e := by decide +kernel
private instance (a b c d : Nat) : Decidable (Cross a b c d) := by unfold Cross; infer_instance
private def accepts (p : Equiv.Perm (Fin (2*2))) : Bool :=
  edges.all fun e =>
    let (a,b,c,d) := e
    let l := finProdFinEquiv.trans p
    decide (¬Cross (l a) (l b) (l c) (l d))
private def choices := Finset.univ.filter (fun p => accepts p = true)
private theorem count_choices : choices.card ≤ 8 := by decide +kernel
end FoldCertificate
open FoldCertificate
theorem Bounds.map_2_2 : Bounds.map_2_2.Statement := by
  let encode (f : {l : Cell ≃ Fin (2*2) // IsFolding l}) : choices := by
    let p := finProdFinEquiv.symm.trans f.val
    refine ⟨p,Finset.mem_filter.mpr ⟨Finset.mem_univ _,?_⟩⟩
    apply List.all_eq_true.mpr
    intro e he
    obtain ⟨a,b,c,d⟩ := e
    have ok := admissible (a,b,c,d) he
    simp only [p,Equiv.trans_apply,Equiv.symm_apply_apply]
    apply decide_eq_true
    rcases ok with ⟨h₁,h₂,h₃,h₄,h₅⟩ | ⟨h₁,h₂,h₃,h₄,h₅⟩
    · exact f.property.1 a b c d h₁ h₂ h₃ h₄ h₅
    · exact f.property.2 a b c d h₁ h₂ h₃ h₄ h₅
  have inj : Function.Injective encode := by
    intro f g h
    apply Subtype.ext
    apply Equiv.ext
    intro c
    have e := congrArg (fun t : choices => t.val (finProdFinEquiv c)) h
    simpa [encode] using e
  have card := Nat.card_le_card_of_injective encode inj
  exact card.trans (by simpa [Nat.card_eq_fintype_card] using count_choices)

/-- `LeapsInBounds.Folding.UpperBound 2 2 8`, exported: A map of 2 by 2 cells can be folded in at most 8 ways. The theorem above is private to this module, as are its helpers. -/
public theorem LeapsInBounds.Proofs.MapFoldingSearch.upper_2_2 : LeapsInBounds.Folding.UpperBound 2 2 8 :=
  Bounds.map_2_2
