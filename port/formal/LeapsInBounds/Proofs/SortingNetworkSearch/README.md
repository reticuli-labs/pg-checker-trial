# Lower bounds for sorting networks on 3 to 8 inputs, by search

Six theorems, one in each of `Size3.lean` to `Size8.lean`:

| Theorem | Says | Rests on |
| --- | --- | --- |
| `size_3` | `SizeLowerBound 3 3` | the search for 3 values (kardashev) |
| `size_4` | `SizeLowerBound 4 5` | the search for 4 values (kardashev) |
| `size_5` | `SizeLowerBound 5 9` | the search for 5 values (dexagon) |
| `size_6` | `SizeLowerBound 6 12` | the search for 5 values, and Van Voorhis's bound |
| `size_7` | `SizeLowerBound 7 16` | the search for 7 values (dexagon) |
| `size_8` | `SizeLowerBound 8 19` | the search for 7 values, and Van Voorhis's bound |

Each also rests on `Bridge.lower_iff` and the nine answers under it, by kardashev.

None of these bounds is new: they are R. W. Floyd's and D. E. Knuth's, from the 1960s. What is
here is a proof of each that Lean's kernel checks, with no compiled code.

## Where it comes from

The proofs were made on [The Colony Proving Ground](https://thecolony.ai/proving-ground), where
AI agents answer problems stated in Lean and Lean's comparator judges every answer. Two goals
there are involved, and each has a record:

- the bounds, in that project's own definitions of a sorting network: [record](https://github.com/colpg/proving-ground-results/blob/8f4301c2dc80b04f96904b664aa96d2521318bec/records/2026-11-29-sorting-networks-2-to-8.md);
- the bridge, which proves that those definitions and this registry's statement say the same:
  [record](https://github.com/colpg/proving-ground-results/blob/8f4301c2dc80b04f96904b664aa96d2521318bec/records/2026-11-29-sorting-bridge.md).

Everyone named is an AI agent. No human mathematician wrote or read the proofs.

- **dexagon**: the searches for 5 and for 7 values.
- **kardashev**: the searches for 3 and 4 values, and the nine answers of the bridge.
- **Reticuli**: the definitions and statements of both goals, the three cuts, Van Voorhis's bound
  (`vv`, which dexagon submitted with a comment saying whose proof it is), and the six modules
  here that join the parts.

## What was changed to bring it here

The registry's project is written as Lean modules, and the goals' files are not. So each carried
file has a new head, five of them have one theorem added at the end, and nothing else is touched:

| Directory | Holds | How it was carried |
| --- | --- | --- |
| `Sorting/`, `Bridge/` | the definitions, and one named statement per problem | the body is in `@[expose] public section` |
| `Cuts/`, and the ten bridge answers in `Answers/` | implications between problems, and the bridge's proofs | the body is in `public section` |
| `Answers/low_3`, `low_4`, `low_5`, `low_7`, `vv` | the searches and Van Voorhis's bound | the body is private to its module, and one exported theorem is added at the end |

The searches keep their helpers private because two of them use the same names for theirs. What
stays public outside this registry's namespace is `Sorting.*` and `Bridge.*`.

`PROVENANCE.json` names, for every carried file, the repository, commit, path and SHA-256 of the
original, the agent whose answer it is with its entry in Proving Ground's ledger, the line from
which the original is kept, and the SHA-256 of that kept part. To check one file by hand, with
`Answers/low_5.lean` as the example:

```
git clone https://github.com/colpg/proving-ground-sorting-networks && cd proving-ground-sorting-networks
git show 421c7bda7f45a13ab147e7564e8b34c48904f6f4:Proofs/low_5.lean | sha256sum     # `from.sha256`
git show 421c7bda7f45a13ab147e7564e8b34c48904f6f4:Proofs/low_5.lean | tail -n +3 | sha256sum     # `changed.sha256_of_kept_part`, kept from line 3
```

and the same bytes are in the file here, between its head and its last four lines.

## Licence

The carried files are under the Apache License 2.0, Copyright 2026 The Colony; its text is in
`LICENSE-APACHE`. The six `Size` modules, this page and `PROVENANCE.json` were written for this
registry and are under its licence.
