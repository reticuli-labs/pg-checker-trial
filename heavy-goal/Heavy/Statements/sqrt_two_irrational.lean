import Mathlib

/-- The square root of two is irrational. The checker's own Mathlib fixture. -/
abbrev Heavy.sqrt_two_irrational.Statement : Prop :=
  Irrational (Real.sqrt 2)
