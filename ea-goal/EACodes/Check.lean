import EACodes.Basic

/-!
A checker for a given code, with the proof that what it accepts is a code.

`accepts n k d g` is a computation. `accepts_sound` says: when it gives `true`, `MaxEnt n k d` holds. That proof
is read once, with the library, by Lean's kernel. A given code is then data: the program in `Main.lean` reads
the operators from a file and runs `accepts` as compiled code.

What such a run adds to what a result rests on is Lean's compiler: that the compiled program computes what the
definition says. No definition here is given another implementation, and none is taken from outside Lean.
-/

namespace EACodes

/-- The condition on one product, as a computation. -/
def good (n d : Nat) (g : List Pauli) (s : Nat) : Bool :=
  decide (d ≤ (pick g s).weight n) && g.any (fun q => !((pick g s).commutes n q))

/-- The condition on the products numbered 1 to `m`. -/
def allGood (n d : Nat) (g : List Pauli) : Nat → Bool
  | 0 => true
  | m + 1 => good n d g (m + 1) && allGood n d g m

theorem good_spec {n d : Nat} {g : List Pauli} {s : Nat} (h : good n d g s = true) :
    d ≤ (pick g s).weight n ∧ ∃ q, q ∈ g ∧ (pick g s).commutes n q = false := by
  simpa [good] using h

theorem allGood_spec {n d : Nat} {g : List Pauli} :
    ∀ m : Nat, allGood n d g m = true → ∀ s : Nat, 0 < s → s ≤ m → good n d g s = true
  | 0, _, s, h0, hs => absurd hs (by omega)
  | m + 1, h, s, h0, hs => by
    have h' : (good n d g (m + 1) && allGood n d g m) = true := h
    rw [Bool.and_eq_true] at h'
    by_cases hsm : s = m + 1
    · rw [hsm]; exact h'.1
    · exact allGood_spec m h'.2 s h0 (by omega)

/-- The whole test of a list of operators: their number, their size, and every product. -/
def accepts (n k d : Nat) (g : List Pauli) : Bool :=
  (g.length == 2 * k && g.all (fun p => decide (p.x < 2 ^ n) && decide (p.z < 2 ^ n))) &&
    allGood n d g (2 ^ (2 * k) - 1)

/-- What the checker accepts is a code. -/
theorem accepts_sound {n k d : Nat} {g : List Pauli} (h : accepts n k d g = true) : MaxEnt n k d := by
  have h1 : ((g.length == 2 * k && g.all (fun p => decide (p.x < 2 ^ n) && decide (p.z < 2 ^ n))) &&
      allGood n d g (2 ^ (2 * k) - 1)) = true := h
  rw [Bool.and_eq_true] at h1
  have h2 : (g.length == 2 * k && g.all (fun p => decide (p.x < 2 ^ n) && decide (p.z < 2 ^ n))) = true := h1.1
  rw [Bool.and_eq_true] at h2
  have hlen : g.length = 2 * k := by simpa using h2.1
  have hb : ∀ p, p ∈ g → p.x < 2 ^ n ∧ p.z < 2 ^ n := by
    intro p hp
    have hp' := List.all_eq_true.mp h2.2 p hp
    simpa using hp'
  unfold MaxEnt
  refine ⟨g, hlen, hb, ?_⟩
  intro s h0 hs
  exact good_spec (allGood_spec _ h1.2 s h0 (by first | omega | exact Nat.le_sub_one_of_lt hs))

end EACodes
