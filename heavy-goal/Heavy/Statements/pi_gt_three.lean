import Mathlib

/-- Pi is greater than three. -/
abbrev Heavy.pi_gt_three.Statement : Prop :=
  (3 : ℝ) < Real.pi
