import DegDiam.Statements
import Proofs.bridge
import Mathlib

theorem DegDiam.petersen : DegDiam.petersen.Statement :=
  DegDiam.bridge [[1, 4, 5], [0, 2, 6], [1, 3, 7], [2, 4, 8], [3, 0, 9],
                  [0, 7, 8], [1, 8, 9], [2, 9, 5], [3, 5, 6], [4, 6, 7]] 3 2
    (DegDiam.ok_of_okAll (by decide))
