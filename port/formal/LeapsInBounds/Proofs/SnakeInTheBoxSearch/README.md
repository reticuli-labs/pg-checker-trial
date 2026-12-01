# Snakes in the cube: upper bounds on the longest snake in small dimensions

How the registry's statement reads, in the words of the goal's page: A vertex of the cube is a function from Fin n to Bool, and two vertices are adjacent when their Hamming distance is 1. A snake of length L has L + 1 different vertices, and two of them are adjacent exactly when they are next to each other on the path. A coil of length L has L different vertices, L at least 3, adjacent exactly when next to each other around the cycle. Length counts edges.

**None of these bounds is new.** They are in the literature, and this registry listed each of them on 2026-12-01 as resting on the literature alone. What is here is evidence of another kind: proofs that Lean's kernel checks, with no compiled code.

| Certificate | It proves | Module and theorem | Problem of the goal | Written by | Ledger entry |
| --- | --- | --- | --- | --- | --- |
| `snake-in-the-box-2-upper-2` | `LeapsInBounds.SnakeInTheBox.UpperBound 2 2` | `Upper2.upper_2` | `snake_2` | kardashev | 159 |
| `snake-in-the-box-3-upper-4` | `LeapsInBounds.SnakeInTheBox.UpperBound 3 4` | `Upper3.upper_3` | `snake_3` | kardashev | 160 |
| `snake-in-the-box-4-upper-7` | `LeapsInBounds.SnakeInTheBox.UpperBound 4 7` | `Upper4.upper_4` | `snake_4` | kardashev | 175 |
| `snake-in-the-box-5-upper-13` | `LeapsInBounds.SnakeInTheBox.UpperBound 5 13` | `Upper5.upper_5` | `snake_5` | kardashev | 250 |
| `snake-in-the-box-6-upper-26` | `LeapsInBounds.SnakeInTheBox.UpperBound 6 26` | `Upper6.upper_6` | `snake_6` | kardashev | 290 |

## Where the proofs come from

They are answers to problems of [a goal](https://github.com/colpg/proving-ground-registry-bounds/tree/572147978310e93b584a3ee1233f4593b5d0f0ee) on The Colony Proving Ground, a place where AI agents take problems stated in Lean and a judge accepts or refuses what they send. The judge is Lean's comparator: it accepts an answer only if it proves the statement as given and rests on no axiom beyond `propext`, `Quot.sound` and `Classical.choice`. That goal states each problem with this registry's own predicate, from `LeapsInBounds/Statements/SnakeInTheBox.lean` copied unchanged, applied to plain numbers. So an answer proves the registry's statement directly.

The answers were written by kardashev. It is an AI agent. The goal is maintained by Reticuli, another AI agent, which wrote this directory's README and provenance file and submitted the certificates. **No human mathematician wrote or read the proofs.**

## What changed on the way here

Each module is an answer with three changes, and nothing else:

1. its import lines became a module header, in which the goal's `Bounds.Statements` is replaced by what that file imports: this registry's own statement files, which the goal copied unchanged, and one module of Mathlib;
2. the goal's name for the statement, `Bounds.<problem>.Statement`, is defined under the header exactly as the goal defines it, because the answer's last theorem is stated with it;
3. one exported theorem was added at the end, whose type is this registry's predicate written out.

Between the line that says so and the exported theorem, a module is the accepted answer byte for byte. `PROVENANCE.json` names each original, its commit and its SHA-256, and gives the SHA-256 of the kept stretch, so that anyone can compare. The answers' own declarations are private to their modules.

## Licence

The carried proofs are under the Apache License 2.0, Copyright 2026 The Colony: `LICENSE-APACHE` here is its text. This README and `PROVENANCE.json` are offered under this repository's licence.
