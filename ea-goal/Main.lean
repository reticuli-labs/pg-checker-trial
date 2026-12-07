import EACodes.Check

/-!
The compiled checker: `eacheck N K D FILE`.

FILE holds the operators as numbers, `x z` for each, in order. A certificate is data: this program reads numbers
from it and nothing else. It prints one line and exits 0 when `EACodes.accepts` gives true, 1 when it gives
false, 2 when it was not given what it needs.
-/

/-- Every run of digits in a text, as a number, in order. -/
def numbers (s : String) : List Nat :=
  go s.toList none []
where
  go : List Char → Option Nat → List Nat → List Nat
    | [], cur, acc => (match cur with | some v => v :: acc | none => acc).reverse
    | c :: cs, cur, acc =>
      if c.isDigit then go cs (some (cur.getD 0 * 10 + (c.toNat - 48))) acc
      else go cs none (match cur with | some v => v :: acc | none => acc)

/-- Numbers two by two. -/
def pairs : List Nat → List EACodes.Pauli
  | x :: z :: rest => ⟨x, z⟩ :: pairs rest
  | _ => []

def main (args : List String) : IO UInt32 := do
  match args with
  | [ns, ks, ds, path] =>
    match numbers ns, numbers ks, numbers ds with
    | [n], [k], [d] =>
      let text ← IO.FS.readFile (System.FilePath.mk path)
      let v := numbers text
      if v.length % 2 != 0 then
        IO.println "NOT A CERTIFICATE: an odd count of numbers"
        return 2
      if EACodes.accepts n k d (pairs v) then
        IO.println s!"ACCEPTED: {v.length / 2} operators on {n} qubits, {k} logical, distance at least {d}"
        return 0
      else
        IO.println "REJECTED"
        return 1
    | _, _, _ =>
      IO.eprintln "use: eacheck N K D FILE"
      return 2
  | _ =>
    IO.eprintln "use: eacheck N K D FILE"
    return 2
