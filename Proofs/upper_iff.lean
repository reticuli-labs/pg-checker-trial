import Cuts.upper_iff_by_directions
import Proofs.to_theirs
import Proofs.to_ours
-- The closing proof of cut upper_iff_by_directions: written from names, and judged like any other answer.

theorem Bridge.upper_iff : Bridge.upper_iff.Statement := Bridge.upper_iff_by_directions Bridge.to_theirs Bridge.to_ours
