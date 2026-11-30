/-!
# A graph as lists of neighbours, and a check that a machine can run

The registry Leaps in Bounds states the degree-diameter problem with Mathlib's graphs:
`LowerBound d k n` says that some graph on `n` vertices has no vertex with more than `d` neighbours
and has every two vertices joined by a walk of at most `k` steps. Every problem of this goal is
stated with that predicate, and with nothing of this file.

This file gives a way to write a graph down and a check of it that Lean's kernel can evaluate. The
problem `bridge` says that a graph which passes the check is a graph in the registry's sense. Until
somebody has proved `bridge`, nothing rests on this file.

The conventions:

* **A graph is a list of lists.** Entry `u` holds the neighbours of vertex `u`. The vertices are the
  numbers `0` to `adj.length - 1`.
* **A set of vertices is one number**: vertex `v` is in the set when bit `v` of the number is set.
* **A vertex passes** (`ok`) when its list has at most `d` entries, when each vertex in its list
  has it in its own list in turn, and when every vertex of the graph is within `k` steps of it.
* A neighbour that is listed twice counts twice against `d`. A vertex that lists itself does no
  harm: a loop is not an edge of a simple graph, and it counts against `d` all the same.
* A neighbour outside the graph makes its vertex fail: a vertex outside the graph has an empty list
  and cannot list anybody in turn.

Nothing here needs Mathlib.
-/

namespace DegDiam

/-- The set of the vertices in a list, as one number: bit `v` is set when `v` is in the list. -/
def mask (l : List Nat) : Nat := l.foldl (fun m v => m ||| (1 <<< v)) 0

/-- One step outwards, vertex by vertex. `masks` holds, for the vertices not yet looked at, their
neighbours as a set. `r` is the set `s` we started from with the vertices already looked at shifted
away, so its lowest bit says whether the next vertex is in `s`. `acc` is what has been reached. -/
def growAux : List Nat → Nat → Nat → Nat
  | [], _, acc => acc
  | m :: ms, r, acc => growAux ms (r / 2) (if r % 2 = 1 then acc ||| m else acc)

/-- One step outwards: every vertex of `s`, and every neighbour of a vertex of `s`. -/
def grow (masks : List Nat) (s : Nat) : Nat := growAux masks s s

/-- The vertices within `k` steps of `u`. -/
def ball (masks : List Nat) : Nat → Nat → Nat
  | 0, u => 1 <<< u
  | k + 1, u => grow masks (ball masks k u)

/-- The set of all `n` vertices. -/
def full (n : Nat) : Nat := 2 ^ n - 1

/-- Vertex `u` passes: at most `d` neighbours, each of which lists `u` in turn, and every vertex of
the graph within `k` steps of `u`. -/
def ok (adj : List (List Nat)) (d k u : Nat) : Bool :=
  decide ((adj.getD u []).length ≤ d)
    && (adj.getD u []).all (fun v => (adj.getD v []).contains u)
    && (ball (adj.map mask) k u == full adj.length)

/-- Every vertex passes. -/
def okAll (adj : List (List Nat)) (d k : Nat) : Bool := (List.range adj.length).all (ok adj d k)

/-- If every vertex passes at once, each one passes. For small graphs one `decide` does it. -/
theorem ok_of_okAll {adj : List (List Nat)} {d k : Nat} (h : okAll adj d k = true)
    (u : Nat) (hu : u < adj.length) : ok adj d k u = true :=
  List.all_eq_true.mp h u (List.mem_range.mpr hu)

/-- If the vertices from `a` up to `a + len` pass together, each of them passes. For larger graphs
this lets the check be done in several lemmas, a stretch of vertices in each. -/
theorem ok_of_range {adj : List (List Nat)} {d k a len : Nat}
    (h : (List.range' a len).all (ok adj d k) = true)
    (u : Nat) (h1 : a ≤ u) (h2 : u < a + len) : ok adj d k u = true :=
  List.all_eq_true.mp h u (List.mem_range'_1.mpr ⟨h1, h2⟩)

-- The conventions above, each checked.
-- A set as a number: {0, 2, 3} is 1 + 4 + 8.
example : mask [0, 2, 3] = 13 := by decide
example : full 5 = 31 := by decide
-- The path 0 - 1 - 2 - 3: from vertex 0, one step reaches {0, 1} and two steps reach {0, 1, 2}.
example : ball ([[1], [0, 2], [1, 3], [2]].map mask) 1 0 = 3 := by decide
example : ball ([[1], [0, 2], [1, 3], [2]].map mask) 2 0 = 7 := by decide
-- So the path on four vertices has diameter 3 and not 2.
example : okAll [[1], [0, 2], [1, 3], [2]] 2 3 = true := by decide
example : okAll [[1], [0, 2], [1, 3], [2]] 2 2 = false := by decide
-- The cycle on five vertices: two neighbours each, and everything within two steps.
example : okAll [[1, 4], [0, 2], [1, 3], [2, 4], [3, 0]] 2 2 = true := by decide
-- One neighbour too many for d = 1.
example : okAll [[1, 4], [0, 2], [1, 3], [2, 4], [3, 0]] 1 2 = false := by decide
-- Vertex 0 lists 1 and vertex 1 does not list 0 in turn: vertex 0 fails.
example : ok [[1], [2], [1]] 2 2 0 = false := by decide
-- A neighbour outside the graph: vertex 0 fails.
example : ok [[1, 7], [0]] 2 1 0 = false := by decide
-- Two triangles that are not joined: nothing reaches the other triangle, however many steps.
example : ok [[1, 2], [0, 2], [0, 1], [4, 5], [3, 5], [3, 4]] 2 5 0 = false := by decide
-- The Petersen graph: 10 vertices, three neighbours each, everything within two steps.
example : okAll [[1, 4, 5], [0, 2, 6], [1, 3, 7], [2, 4, 8], [3, 0, 9],
                 [0, 7, 8], [1, 8, 9], [2, 9, 5], [3, 5, 6], [4, 6, 7]] 3 2 = true := by decide

end DegDiam
