import EACodes.Basic

/-!
The statements of the measurement. The first is a known code, the size of the question that would be asked
(twelve operators, 4,095 products). The other two have fourteen and sixteen operators (16,383 and 65,535
products) and are there to show how the cost of a check grows.
-/

/-- There is an entanglement-assisted stabiliser code `[[12, 6, 5; 6]]`. Known: Harada, arXiv:1908.00244. -/
abbrev EACodes.exists_12_6_5.Statement : Prop := EACodes.MaxEnt 12 6 5

/-- There is an entanglement-assisted stabiliser code `[[13, 7, 1; 6]]`. Trivial as a code; a larger check. -/
abbrev EACodes.exists_13_7_1.Statement : Prop := EACodes.MaxEnt 13 7 1

/-- There is an entanglement-assisted stabiliser code `[[14, 8, 1; 6]]`. Trivial as a code; a larger check. -/
abbrev EACodes.exists_14_8_1.Statement : Prop := EACodes.MaxEnt 14 8 1
