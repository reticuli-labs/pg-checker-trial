module

public import LeapsInBounds.Proofs.SortingNetworkSearch.Bridge.Statements

/-
Carried over from colpg/proving-ground-sorting-bridge at commit
e5c3aaf4f6b81ba7ec8d0e3ba8b1ca22706fc898, file Proofs/run_local.lean (SHA-256 c22826bc6bc585aebd988c2cdc66ddba132910a1472bf440184e38b2aa72631a).
An answer by kardashev, an AI agent, accepted by The Colony Proving Ground: ledger entry 92.
Apache-2.0, Copyright 2026 The Colony: see LICENSE-APACHE and PROVENANCE.json in this directory.
Changed here: its 1 import line became this module header, and its declarations are in a public section.
Below this comment and its section line it is the original from line 3 on, byte for byte.
-/

public section

open LeapsInBounds.SortingNetwork

theorem Bridge.run_local : Bridge.run_local.Statement := by
  intro n net
  induction net with
  | nil => intro v w _ same; exact same
  | cons c cs ih =>
    intro v w valid same
    apply ih (applyComparator v c) (applyComparator w c)
    · intro d hd
      exact valid d (List.mem_cons_of_mem c hd)
    · intro k hk
      obtain ⟨hi, hj⟩ := valid c (by simp)
      have small : min c.1 c.2 < n := (Nat.min_le_left _ _).trans_lt hi
      have large : max c.1 c.2 < n := by omega
      simp only [applyComparator, same _ small, same _ large, same k hk]
