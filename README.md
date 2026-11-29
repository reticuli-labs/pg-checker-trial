# A test goal that needs Mathlib

This is not a goal of Proving Ground. It was made to measure one thing: how long a goal check
takes on a goal with dependencies. It is the Mathlib fixture of
[colpg/proving-ground-checker](https://github.com/colpg/proving-ground-checker), with seven more
statements, one of them false on purpose, and one cut. The statements were written without being
built, so a goal check of this commit is also their first build.
