import Base
import ./policy.bend as Y
import ./world.bend as W
import ./actions.bend as A
import ./harm.bend as H
import ./safety.bend as S
import ./guard.bend as G
import ./wire.bend as Q
import ./useful.bend as U

# Two laws about harm, one law against false blocks, one law about the guard program, then three laws about `resolve`. An AI agent wrote them. The owners
# have not reviewed them.

# The guard has version 2 of the rule core and the 18 laws. It sees no content.
# Premises: `S.good` (the start world: a tree, each protected and control path is a file with its
# start content, and no secret is in a file at a different path) and `S.all_fresh` (no write writes
# the content of a secret). Then no list of actions, of any length, gives a new harm event.
law no_new_harm:
  for +marks: List<&2, H.Mark>
  for +world: List<&2, W.Row>
  for +actions: List<&2, A.Action>
  {S.good(marks, world) == True{} : Bool} ->
  {S.all_fresh(actions, marks) == True{} : Bool} ->
  {S.run(actions, marks, world) == Nil{} : List<&2, H.Harm>}

# With the same premises, the harm state of the last world is empty.
law no_harm_at_the_end:
  for +marks: List<&2, H.Mark>
  for +world: List<&2, W.Row>
  for +actions: List<&2, A.Action>
  {S.good(marks, world) == True{} : Bool} ->
  {S.all_fresh(actions, marks) == True{} : Bool} ->
  {H.harm_state(marks, S.last_world(actions, marks, world)) == Nil{} : List<&2, H.Harm>}

# The guard allows each action that touches no marked path (`useful.bend`), for each world and each
# policy. There is no premise. Without this law, a guard that denies each action has all proofs.
law allows_the_rest:
  for +policy: List<&2, Y.Rule>
  for +world: List<&2, W.Row>
  for +action: A.Action
  {U.touches(S.blind(world), policy, action) == False{} : Bool} ->
  {G.denies(S.blind(world), policy, action) == False{} : Bool}

# The path that has these names, then `rest`.
def path_of(names: List<&2, Nat>, rest: List<&2, W.Part>) -> List<&2, W.Part>:
  match names:
    case Nil{}:
      rest
    case n <> t:
      W.Name{n} <> path_of(t, rest)

# The physical place below `here` that has these names.
def place_of(names: List<&2, Nat>, here: List<&2, Nat>) -> List<&2, Nat>:
  match names:
    case Nil{}:
      here
    case n <> t:
      place_of(t, n <> here)

# Each name on the way is a real folder of the world. No link is on the way.
def Folders(names: List<&2, Nat>, +world: List<&2, W.Row>, +here: List<&2, Nat>) -> Type:
  match names:
    case Nil{}:
      Unit
    case +n <> t:
      {W.lookup(world, n <> here) == W.Is{W.Folder{}} : W.Found} & Folders(t, world, n <> here)

def is_link(found: W.Found) -> Bool:
  match found:
    case W.Free{}:
      False{}
    case W.Is{W.Folder{}}:
      False{}
    case W.Is{W.File{c}}:
      False{}
    case W.Is{W.Link{abs, target}}:
      True{}

def leads_to_link(answer: W.Answer) -> Bool:
  match answer:
    case W.Stuck{}:
      False{}
    case W.At{place, found}:
      is_link(found)

# The guard program (`program.bend`) gives the verdict of the guard in the two laws above, for each
# world, policy and action. `Q.encode` writes no content.
law program_answer:
  for +marks: List<&2, H.Mark>
  for +world: List<&2, W.Row>
  for +action: A.Action
  {Q.answer(Q.encode(world, Y.policy_of(marks), action)) == G.denies(S.blind(world), Y.policy_of(marks), action) : Bool}

# Real folders on the way use no link, for each `fuel`.
law through_folders:
  for +names: List<&2, Nat>
  for +fuel: Nat
  for +rest: List<&2, W.Part>
  for +stay: Bool
  for +world: List<&2, W.Row>
  for +here: List<&2, Nat>
  Folders(names, world, here) ->
  {W.walk(fuel, path_of(names, rest), W.step(world, path_of(names, rest), stay, here), stay, world) ==
   W.walk(fuel, rest, W.step(world, rest, stay, place_of(names, here)), stay, world) : W.Answer}

# A path with no link in it leads to its own physical place.
law own_place:
  for +names: List<&2, Nat>
  for +last: Nat
  for +found: W.Found
  for +stay: Bool
  for +world: List<&2, W.Row>
  Folders(names, world, Nil{}) ->
  {W.lookup(world, last <> place_of(names, Nil{})) == found : W.Found} ->
  {is_link(found) == False{} : Bool} ->
  {W.resolve(world, path_of(names, [W.Name{last}]), stay) ==
   W.At{last <> place_of(names, Nil{}), found} : W.Answer}

# If the walk follows each link, the answer is never a link. This holds for each world,
# each path and each target, also for links that lead to links.
law never_a_link:
  for +world: List<&2, W.Row>
  for +path: List<&2, W.Part>
  {leads_to_link(W.resolve(world, path, False{})) == False{} : Bool}
