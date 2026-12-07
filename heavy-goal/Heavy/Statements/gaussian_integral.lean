import Mathlib

/-- The integral of exp(-b x^2) over the real line is the square root of pi over b (the Gaussian integral). -/
abbrev Heavy.gaussian_integral.Statement : Prop :=
  ∀ b : ℝ, MeasureTheory.integral MeasureTheory.volume (fun x : ℝ => Real.exp (-b * x ^ 2)) = Real.sqrt (Real.pi / b)
