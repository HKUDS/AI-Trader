import Lean.Elab.Frontend
import Lean.Util.CollectAxioms
import Lean.Meta.Basic
open Lean


private def checkEnv : CoreM (Array Json) := do
  let env ← getEnv
  let locals := env.constants.foldStage2 (fun acc n _ => acc.push n) (#[] : Array Name)
  let mut rows := #[]
  for n in locals do
    let some ci := env.find? n | continue
    let isGoal := ci.type.getForallBody.isProp && ci.isDefinition
    let mut depends := #[]
    let mut localDeps := #[]
    for symbol in ci.getUsedConstantsAsSet.toList do
      if let some idx := env.getModuleIdxFor? symbol then
        let origin := env.header.moduleNames[idx.toNat]!
        if origin.getRoot == `ResearchCore || origin.getRoot == `ResearchExtensions || origin == `ReportModels.NovemberSupport then
          depends := depends.push (Json.mkObj [("name", toJson symbol.toString), ("module", toJson origin.toString)])
      else if locals.contains symbol then
        localDeps := localDeps.push symbol.toString
    if !ci.isTheorem && !ci.isAxiom && !isGoal && depends.isEmpty && localDeps.isEmpty then continue
    let typ := ci.type
    let uses := typ.getUsedConstants.filter fun id => locals.contains id
    let axioms ← collectAxioms n
    let mut proves := #[]
    let mut disproves := #[]
    let mut instances := #[]
    if ci.isTheorem then
      for use in uses do
        let some target := env.find? use | continue
        if !target.isDefinition || !target.type.getForallBody.isProp then continue
        let (ok, neg) ← Meta.MetaM.run' do
          Meta.forallTelescope target.type fun xs _ => do
            let prop ← Meta.mkForallFVars xs (mkAppN (mkConst use (target.levelParams.map Level.param)) xs)
            let pos ← Meta.isDefEq prop typ
            let neg ← Meta.isDefEq (mkNot prop) typ
            return (pos, neg)
        if neg then disproves := disproves.push use.toString
        if ok then proves := proves.push use.toString
        if !ok && !neg then
          let body := typ.getForallBody
          let atom := if body.isAppOf ``Not then body.appArg! else body
          if atom.getAppFn.isConstOf use then
            instances := instances.push use.toString
    rows := rows.push (Json.mkObj [
      ("name", toJson n.toString),
      ("kind", toJson (if ci.isAxiom then "axiom" else if ci.isTheorem then "theorem" else if isGoal then "goal" else "definition")),
      ("library", Json.arr depends),
      ("local", toJson localDeps),
      ("internal", toJson n.isInternal),
      ("proves", toJson proves),
      ("instances", toJson instances),
      ("disproves", toJson disproves),
      ("axioms", toJson (axioms.map Name.toString))])
  return rows

unsafe def main : IO Unit := do
  Lean.enableInitializersExecution
  let text ← (← IO.getStdin).readToEnd
  let context := Parser.mkInputContext text "Audit.lean"
  let (header, parserState, messages) ← Parser.parseHeader context
  let opts := ({} : Options).setBool `Elab.async false
  let (env, msgs) ← Elab.processHeader header opts messages context (trustLevel := 0) (mainModule := `Audit)
  let s ← Elab.IO.processCommands context parserState (Elab.Command.mkState env msgs opts)
  let mut diagnostics := #[]
  for msg in s.commandState.messages.toList do
    diagnostics := diagnostics.push (← msg.toString)
  let rows ← if s.commandState.messages.hasErrors then pure #[] else
      checkEnv.toIO' {fileName := "Audit.lean", fileMap := context.fileMap} {env := s.commandState.env}
  IO.println ("FINLEAN_RESULT " ++ (Json.mkObj [
    ("imports",toJson (env.header.imports.map fun i => i.module.toString)),
    ("compiled", toJson (!s.commandState.messages.hasErrors)),
    ("messages", toJson diagnostics),
    ("declarations", Json.arr rows)]).compress)
