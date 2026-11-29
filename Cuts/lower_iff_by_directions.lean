import Bridge.Statements
open LeapsInBounds

theorem Bridge.lower_iff_by_directions (h1 : Bridge.to_theirs.Statement) (h2 : Bridge.to_ours.Statement) :
    Bridge.lower_iff.Statement := by
  intro n s
  constructor
  · intro hno net hn hs
    apply Classical.byContradiction
    intro hlt
    exact hno (h2 n s ⟨net, hn, hs, by omega⟩)
  · intro hlow hhas
    obtain ⟨net, hn, hs, hle⟩ := h1 n s hhas
    have := hlow net hn hs
    omega
