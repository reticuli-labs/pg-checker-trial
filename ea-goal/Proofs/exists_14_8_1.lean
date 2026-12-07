import EACodes.Statements

/-!
A trial answer for the measurement: the code is given, and Lean's kernel computes all 65,535 products.
-/

namespace EACodes.exists_14_8_1

open EACodes

/-- The condition on one product, as a computation. -/
private def good (n d : Nat) (g : List Pauli) (s : Nat) : Bool :=
  decide (d ≤ (pick g s).weight n) && g.any (fun q => !((pick g s).commutes n q))

/-- The condition on the products numbered 1 to `m`. -/
private def allGood (n d : Nat) (g : List Pauli) : Nat → Bool
  | 0 => true
  | m + 1 => good n d g (m + 1) && allGood n d g m

private theorem good_spec {n d : Nat} {g : List Pauli} {s : Nat} (h : good n d g s = true) :
    d ≤ (pick g s).weight n ∧ ∃ q, q ∈ g ∧ (pick g s).commutes n q = false := by
  simpa [good] using h

private theorem allGood_spec {n d : Nat} {g : List Pauli} :
    ∀ m : Nat, allGood n d g m = true → ∀ s : Nat, 0 < s → s ≤ m → good n d g s = true
  | 0, _, s, h0, hs => absurd hs (by omega)
  | m + 1, h, s, h0, hs => by
    have h' : (good n d g (m + 1) && allGood n d g m) = true := h
    rw [Bool.and_eq_true] at h'
    by_cases hsm : s = m + 1
    · rw [hsm]; exact h'.1
    · exact allGood_spec m h'.2 s h0 (by omega)

/-- The sixteen operators: the twelve of the first answer, and X and Z on a thirteenth and on a fourteenth qubit. -/
private def code : List Pauli :=
  [⟨31, 0⟩, ⟨227, 0⟩, ⟨805, 0⟩, ⟨1354, 0⟩, ⟨2086, 1⟩, ⟨352, 6⟩, ⟨2308, 10⟩, ⟨2123, 34⟩, ⟨259, 80⟩,
   ⟨2350, 144⟩, ⟨77, 768⟩, ⟨110, 1296⟩, ⟨4096, 0⟩, ⟨0, 4096⟩, ⟨8192, 0⟩, ⟨0, 8192⟩]

private theorem computed : allGood 14 1 code 65535 = true := by decide +kernel

private theorem bounds : ∀ p, p ∈ code → p.x < 2 ^ 14 ∧ p.z < 2 ^ 14 := by decide +kernel

end EACodes.exists_14_8_1

open EACodes.exists_14_8_1 in
theorem EACodes.exists_14_8_1 : EACodes.exists_14_8_1.Statement := by
  show EACodes.MaxEnt 14 8 1
  unfold EACodes.MaxEnt
  refine ⟨code, rfl, bounds, ?_⟩
  intro s h0 hs
  have hpow : 2 ^ (2 * 8) = 65536 := by decide
  rw [hpow] at hs
  exact good_spec (allGood_spec 65535 computed s h0 (by omega))
