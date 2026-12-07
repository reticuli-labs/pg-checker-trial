import Mathlib

/-- Every complex polynomial of positive degree has a root (the fundamental theorem of algebra). -/
abbrev Heavy.fta.Statement : Prop :=
  ∀ f : Polynomial ℂ, 0 < f.degree → ∃ z : ℂ, f.IsRoot z
