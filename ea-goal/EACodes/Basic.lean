/-!
Entanglement-assisted stabiliser codes with maximal entanglement, in the smallest terms that state them.

A Pauli operator on some qubits is written, up to its phase, as two numbers: `x` marks the qubits on which it
acts as X or Y, `z` those on which it acts as Z or Y (binary digit `i` is qubit `i`). Two such operators commute
when the number of qubits on which they anticommute is even.

A code `[[n, k, d; n - k]]` of this kind is given by its logical group: `2 * k` operators on `n` qubits such that
every product of some of them (not of none)

* acts on at least `d` qubits, and
* fails to commute with at least one of the `2 * k`.

The second condition says that the group meets its own commutant trivially, which is what "maximal
entanglement" means for the code: no part of it is an ordinary stabiliser code.

These definitions are this file's own. They follow Lai and Ashikhmin (arXiv:1602.00413, in the subsection
"Nonexistence of other EA stabilizer Codes"): "A maximal-entanglement EA code can also be uniquely defined by a
logical group", with a logical matrix whose symplectic Gram matrix has rank `2 * k`. Li, Ren, Guan and Liu
(arXiv:2501.15465) call the same object the additive EA-normalizer.
-/

namespace EACodes

/-- A Pauli operator up to its phase. -/
structure Pauli where
  x : Nat
  z : Nat

/-- The product of two operators, up to phase. -/
def Pauli.mul (p q : Pauli) : Pauli := ⟨p.x ^^^ q.x, p.z ^^^ q.z⟩

/-- How many of the lowest `n` binary digits of `a` are ones. -/
def ones : Nat → Nat → Nat
  | 0, _ => 0
  | n + 1, a => a % 2 + ones n (a / 2)

/-- On how many of the first `n` qubits the operator is not the identity. -/
def Pauli.weight (n : Nat) (p : Pauli) : Nat := ones n (p.x ||| p.z)

/-- Whether two operators commute: they anticommute on an even number of the first `n` qubits. -/
def Pauli.commutes (n : Nat) (p q : Pauli) : Bool :=
  (ones n (p.x &&& q.z) + ones n (p.z &&& q.x)) % 2 == 0

/-- The product of the operators of `g` that the binary digits of `s` pick: digit `i` picks the `i`-th. -/
def pick : List Pauli → Nat → Pauli
  | [], _ => ⟨0, 0⟩
  | p :: g, s => if s % 2 = 1 then p.mul (pick g (s / 2)) else pick g (s / 2)

/-- There is an entanglement-assisted stabiliser code `[[n, k, d; n - k]]`. -/
def MaxEnt (n k d : Nat) : Prop :=
  ∃ g : List Pauli, g.length = 2 * k ∧ (∀ p, p ∈ g → p.x < 2 ^ n ∧ p.z < 2 ^ n) ∧
    ∀ s : Nat, 0 < s → s < 2 ^ (2 * k) →
      d ≤ (pick g s).weight n ∧ ∃ q, q ∈ g ∧ (pick g s).commutes n q = false

end EACodes
