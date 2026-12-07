import Lean
open Lean Elab Command in
/-- Prints, as raw names, every constant whose last part starts with `instSetting`, and the main module. -/
elab "#show_inst" : command => do
  let env ← getEnv
  let ns := env.constants.fold (fun (acc : Array Name) n _ =>
    match n with
    | .str _ s => if s.startsWith "instSetting" then acc.push n else acc
    | _ => acc) #[]
  logInfo m!"main module {repr env.mainModule}: {repr ns}"
