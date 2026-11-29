import Cuts.lower_iff_by_directions
import Proofs.to_theirs
import Proofs.to_ours
-- The closing proof of cut lower_iff_by_directions: written from names, and judged like any other answer.

theorem Bridge.lower_iff : Bridge.lower_iff.Statement := Bridge.lower_iff_by_directions Bridge.to_theirs Bridge.to_ours
