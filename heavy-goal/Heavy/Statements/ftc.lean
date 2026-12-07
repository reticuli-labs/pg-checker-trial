import Mathlib

/-- The integral of a derivative over an interval is the difference of the function's values at its ends (the fundamental theorem of calculus). -/
abbrev Heavy.ftc.Statement : Prop :=
  ∀ (f f' : ℝ → ℝ) (a b : ℝ), (∀ x ∈ Set.uIcc a b, HasDerivAt f (f' x) x) →
    IntervalIntegrable f' MeasureTheory.volume a b →
    intervalIntegral f' a b MeasureTheory.volume = f b - f a
