import Mathlib

/-- The square root of two is irrational. -/
abbrev Fixture.sqrt_two_irrational.Statement : Prop := Irrational (Real.sqrt 2)

/-- The square root of three is irrational. -/
abbrev Fixture.sqrt_three_irrational.Statement : Prop := Irrational (Real.sqrt 3)

/-- The square root of four is irrational. It is not: this one is there to be refuted. -/
abbrev Fixture.sqrt_four_irrational.Statement : Prop := Irrational (Real.sqrt 4)

/-- Two is less than three, as real numbers. -/
abbrev Fixture.two_lt_three.Statement : Prop := (2 : ℝ) < 3

/-- The exponential function is positive everywhere. -/
abbrev Fixture.exp_pos.Statement : Prop := ∀ x : ℝ, 0 < Real.exp x

/-- Above every natural number there is a prime. -/
abbrev Fixture.primes_unbounded.Statement : Prop := ∀ n : ℕ, ∃ p, n ≤ p ∧ Nat.Prime p

/-- Pi is greater than three. -/
abbrev Fixture.pi_gt_three.Statement : Prop := (3 : ℝ) < Real.pi

/-- The type of numbers below n has n elements. -/
abbrev Fixture.card_fin.Statement : Prop := ∀ n : ℕ, Fintype.card (Fin n) = n
