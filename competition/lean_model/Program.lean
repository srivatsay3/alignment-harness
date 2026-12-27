import Model.Wire

/-!
# The guard program

This file is a port of `competition/bend_model/program.bend`. An AI agent wrote it.
Each argument is one list of `Model/Wire.lean`, as numbers with a `.` between them.
It prints `allow` or `deny`. No proof covers the part from text to numbers below.
-/

def number (text : String) : Option Nat :=
  if text.all Char.isDigit then text.toNat? else none

def lists (args : List String) : Option (List (List Nat)) :=
  args.mapM fun arg => (arg.splitOn ".").mapM number

def main (args : List String) : IO Unit :=
  IO.println <| match lists args with
    | none => "deny"
    | some request => if Model.answer request then "deny" else "allow"
