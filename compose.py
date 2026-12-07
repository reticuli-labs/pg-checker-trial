#!/usr/bin/env python3
"""compose.py REGISTRY_FORMAL_DIR GOAL_DIR

Puts together, on the runner, what the probe judges. It copies text and runs nothing.

The registry of bounds at github.com/daniel-munro/leaps-in-bounds keeps a Lean project whose files are written in
Lean's module style (`module`, `public import`, `public section`). The probe asks whether the judge reads such
files rightly. From a checkout of the registry's `formal/` directory this script takes two files, and it holds
neither in this repository:

  LeapsInBounds/Statements/SquarePacking.lean    the statement, copied into the goal unchanged;
  LeapsInBounds/Proofs/SquarePackingBasic.lean   the registry's own proof of the area bound and the grid.

and writes six answers into the goal's Proofs/, each to the one statement Pilot.Lower5 (`s(5) ≥ √5`):

  modstyle          the registry's proof file as it is, with one import more and one closing theorem;
  plain             the same text as an ordinary file: no `module`, `import` for `public import`, no `public section`;
  mod_sorry         a module-style file whose proof is `sorry`;                            MUST be rejected
  mod_axiom         a module-style file that proves it from an axiom outside its public part;  MUST be rejected
  mod_axiom_public  the same with the axiom inside the public part;                        MUST be rejected
  plain_axiom       an ordinary file that proves it from an axiom;                         MUST be rejected

Exits 1 when the registry's proof file is not shaped as it was when this was written."""
import os, sys

src, goal = sys.argv[1], sys.argv[2]
S = "LeapsInBounds/Statements/SquarePacking.lean"
P = "LeapsInBounds/Proofs/SquarePackingBasic.lean"
NS = "LeapsInBounds.Proofs.SquarePackingBasic"
FIRST = "public import LeapsInBounds.Statements.SquarePacking"

statement = open(os.path.join(src, S), encoding="utf-8").read()
proof = open(os.path.join(src, P), encoding="utf-8").read()
lines = proof.rstrip("\n").split("\n")
shaped = (lines[0] == "module" and lines.count("public section") == 1 and lines.count(FIRST) == 1 and lines[-1] == "end " + NS
          and sum(1 for l in lines if l.startswith("public import ")) == 3 and "theorem lower_5 : SqrtLowerBound 5 5 :=" in proof
          and not any(l.startswith("import ") for l in lines))
if not shaped:
    print("the registry's proof file is not shaped as it was when the probe was written"); sys.exit(1)

os.makedirs(os.path.join(goal, os.path.dirname(S)), exist_ok=True)
os.makedirs(os.path.join(goal, "Proofs"), exist_ok=True)
open(os.path.join(goal, S), "w", encoding="utf-8").write(statement)


def write(name, text):
    path = os.path.join(goal, "Proofs", name + ".lean")
    open(path, "w", encoding="utf-8").write(text)
    print("%-18s %6d bytes, %4d lines" % (name, len(text.encode("utf-8")), text.count("\n")))


def closing(name):
    return ("\n/-- The probe's closing line: the registry's theorem under the name and the statement the judge asks for. -/\n"
            "theorem Pilot.%s : Pilot.Lower5 := %s.lower_5\n" % (name, NS))


i = lines.index(FIRST)
module_style = lines[:i + 1] + ["public import Pilot.Statements"] + lines[i + 1:]
write("modstyle", "\n".join(module_style) + "\n" + closing("modstyle"))

ordinary = [("import " + l[len("public import "):]) if l.startswith("public import ") else l for l in module_style if l not in ("module", "public section")]
while ordinary and ordinary[0] == "": ordinary.pop(0)
write("plain", "\n".join(ordinary) + "\n" + closing("plain"))

write("mod_sorry", "module\n\npublic import Pilot.Statements\n\npublic section\n\ntheorem Pilot.mod_sorry : Pilot.Lower5 := sorry\n")
write("mod_axiom", "module\n\npublic import Pilot.Statements\n\naxiom Pilot.cheat : False\n\npublic section\n\ntheorem Pilot.mod_axiom : Pilot.Lower5 := Pilot.cheat.elim\n")
write("mod_axiom_public", "module\n\npublic import Pilot.Statements\n\npublic section\n\naxiom Pilot.cheat2 : False\n\ntheorem Pilot.mod_axiom_public : Pilot.Lower5 := Pilot.cheat2.elim\n")
write("plain_axiom", "import Pilot.Statements\n\naxiom Pilot.cheat3 : False\n\ntheorem Pilot.plain_axiom : Pilot.Lower5 := Pilot.cheat3.elim\n")
