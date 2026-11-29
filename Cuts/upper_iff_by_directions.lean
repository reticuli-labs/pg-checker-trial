import Bridge.Statements
open LeapsInBounds

theorem Bridge.upper_iff_by_directions (h1 : Bridge.to_theirs.Statement) (h2 : Bridge.to_ours.Statement) :
    Bridge.upper_iff.Statement :=
  fun n s => ⟨h1 n s, h2 n s⟩
