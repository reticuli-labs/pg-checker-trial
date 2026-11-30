import DegDiam.Statements
import Proofs.bridge

def DegDiam.Trial.g : List (List Nat) :=
  [[1, 4, 5], [0, 2, 6], [1, 3, 7], [2, 4, 8], [3, 0, 9], [0, 7, 8], [1, 8, 9], [2, 9, 5], [3, 5, 6], [4, 6, 7]]

theorem DegDiam.Trial.c0 : (List.range' 0 5).all (DegDiam.ok DegDiam.Trial.g 3 2) = true := by decide +kernel
theorem DegDiam.Trial.c1 : (List.range' 5 5).all (DegDiam.ok DegDiam.Trial.g 3 2) = true := by decide +kernel

theorem DegDiam.Trial.all_pass (u : Nat) (hu : u < DegDiam.Trial.g.length) : DegDiam.ok DegDiam.Trial.g 3 2 u = true := by
  have hn : DegDiam.Trial.g.length = 10 := by decide
  rw [hn] at hu
  if h0 : u < 5 then exact DegDiam.ok_of_range DegDiam.Trial.c0 u (by omega) (by omega)
  else exact DegDiam.ok_of_range DegDiam.Trial.c1 u (by omega) (by omega)

-- the shape of an answer to a record problem: "more than 9 vertices", given by a graph on 10
theorem DegDiam.Trial.shape : ∃ n, 9 < n ∧ LeapsInBounds.DegreeDiameter.LowerBound 3 2 n :=
  ⟨10, by decide, DegDiam.bridge DegDiam.Trial.g 3 2 DegDiam.Trial.all_pass⟩
