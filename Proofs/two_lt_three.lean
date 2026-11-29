import Fixture.Statements

theorem Fixture.two_lt_three : Fixture.two_lt_three.Statement := by
  show (2 : ℝ) < 3
  norm_num
