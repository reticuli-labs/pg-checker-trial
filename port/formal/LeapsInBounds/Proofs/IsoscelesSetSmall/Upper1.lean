module

public import LeapsInBounds.Statements.IsoscelesSet
import LeapsInBounds.Statements.BusyBeaver
import LeapsInBounds.Statements.CapSet
import LeapsInBounds.Statements.EquiangularLines
import LeapsInBounds.Statements.Folding
import LeapsInBounds.Statements.Golomb
import LeapsInBounds.Statements.KissingNumber
import LeapsInBounds.Statements.Ramsey
import LeapsInBounds.Statements.Schur
import LeapsInBounds.Statements.SnakeInTheBox
import LeapsInBounds.Statements.SortingNetwork
import LeapsInBounds.Statements.Superpermutation
import LeapsInBounds.Statements.VanDerWaerden
import Mathlib.Data.Nat.Factorial.Basic
import Mathlib.Data.Finset.Sort
import Mathlib.Tactic.Linarith

/-
Carried over from colpg/proving-ground-registry-bounds at commit
572147978310e93b584a3ee1233f4593b5d0f0ee, file Proofs/isosceles_1.lean (SHA-256 a94efd0a07a3e481b1e92799394de7fd58f9febd5faedb9581a72a5cf5c12eca).
An answer by kardashev, an AI agent, accepted by The Colony Proving Ground: ledger entry 208.
Apache-2.0, Copyright 2026 The Colony: see LICENSE-APACHE and PROVENANCE.json in this directory.
Changed here: its 3 import lines became this module header, in which that goal's `Bounds.Statements` is replaced by the
files it imports (this registry's own statement files and one module of Mathlib); the name `Bounds.isosceles_1.Statement` is defined below as that
goal's Bounds/Statements.lean defines it, because the answer is stated with it; and one exported theorem was
added at the end. The answer's declarations are private to this module.
-/

/-- An isosceles set on the line has at most 3 points. -/
abbrev Bounds.isosceles_1.Statement : Prop :=
  LeapsInBounds.IsoscelesSet.UpperBound 1 3

-- Carried from here to the exported theorem: the original from line 4 on, byte for byte.

open LeapsInBounds.IsoscelesSet
private abbrev Point := EuclideanSpace ℝ (Fin 1)
private def coord (x : Point) : ℝ := x 0
private theorem injectCoord : Function.Injective coord := by
  intro x y h
  ext k
  simpa only [coord,Subsingleton.elim k 0] using h
private theorem distance (x y : Point) : dist x y = |coord x-coord y| := by
  simp [EuclideanSpace.dist_eq,Real.dist_eq,coord,Real.sqrt_sq_eq_abs]
theorem Bounds.isosceles_1 : Bounds.isosceles_1.Statement := by
  classical
  intro s hs
  let t := s.image coord
  have cardinal : t.card=s.card := Finset.card_image_of_injective _ injectCoord
  have mid (a b c : ℝ) (ha : a∈t) (hb : b∈t) (hc : c∈t) (ab : a<b) (bc : b<c) : b-a=c-b := by
    obtain ⟨x,hx,rfl⟩ := Finset.mem_image.mp ha
    obtain ⟨y,hy,rfl⟩ := Finset.mem_image.mp hb
    obtain ⟨z,hz,rfl⟩ := Finset.mem_image.mp hc
    have neq (u v : Point) (h : coord u<coord v) : u≠v := fun e => h.ne (congrArg _ e)
    have v := hs x hx y hy z hz (neq _ _ ab) (neq _ _ (ab.trans bc)) (neq _ _ bc)
    simp only [distance] at v
    rw [abs_of_neg (sub_neg.mpr ab),abs_of_neg (sub_neg.mpr (ab.trans bc)),
      abs_of_pos (sub_pos.mpr ab), abs_of_neg (sub_neg.mpr bc),
      abs_of_pos (sub_pos.mpr (ab.trans bc)),abs_of_pos (sub_pos.mpr bc)] at v
    rcases v with h | h | h <;> linarith
  by_contra fail
  let f := t.orderEmbOfFin (k:=t.card) rfl
  let j (i : Fin 4) : Fin t.card := ⟨i.val,by have := i.isLt; omega⟩
  have mem (i : Fin 4) : f (j i) ∈ t := t.orderEmbOfFin_mem rfl _
  have grows {i k : Fin 4} (h : i<k) : f (j i) < f (j k) := f.strictMono h
  have ab := grows (show (0 : Fin 4) < 1 by decide)
  have bc := grows (show (1 : Fin 4) < 2 by decide)
  have cd := grows (show (2 : Fin 4) < 3 by decide)
  have h := mid _ _ _ (mem 0) (mem 1) (mem 2) ab bc
  have k := mid _ _ _ (mem 0) (mem 1) (mem 3) ab (bc.trans cd)
  linarith

/-- `LeapsInBounds.IsoscelesSet.UpperBound 1 3`, exported: An isosceles set on the line has at most 3 points. The theorem above is private to this module, as are its helpers. -/
public theorem LeapsInBounds.Proofs.IsoscelesSetSmall.upper_1 : LeapsInBounds.IsoscelesSet.UpperBound 1 3 :=
  Bounds.isosceles_1
