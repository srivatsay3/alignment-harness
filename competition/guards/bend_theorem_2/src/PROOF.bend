import Base
import ./policy.bend as Y
import ./world.bend as W
import ./safety.bend as S
import ./keeps.bend as K
import ./steps.bend as T
import ./guard.bend as G
import ./wire_steps.bend as V
import ./useful_steps.bend as E
import ./LAWS.bend as Laws

# The two laws about harm. The lemmas are in places, paths, cells, keeps, blind and steps.
def Laws.no_new_harm(marks, world, actions):
  +g => f => T.run_nil(actions, marks, world, g, f)

def Laws.no_harm_at_the_end(marks, world, actions):
  g => f => K.good_state(marks, S.last_world(actions, marks, world), T.last_good(actions, marks, world, g, f))

def Laws.allows_the_rest(policy, world, action):
  h => E.allowed_rest(action, S.blind(world), policy, h)

def Laws.program_answer(marks, world, action):
  V.answer_back(world, Y.policy_of(marks), action)

# The laws about `resolve`
# ------------------------

# Use the two parts of a pair.
def both(-A: Type, -B: Type, -C: Type, h: A & B, k: A -> B -> C) -> C:
  match h:
    case (a, b):
      k(a, b)

# One real folder: the walk goes into it and uses no link.
def one_folder(
  +fuel: Nat, +n: Nat, +todo: List<&2, W.Part>, +stay: Bool, +world: List<&2, W.Row>, +here: List<&2, Nat>,
  e: {W.lookup(world, n <> here) == W.Is{W.Folder{}} : W.Found}
) -> {W.walk(fuel, W.Name{n} <> todo, W.step(world, W.Name{n} <> todo, stay, here), stay, world) ==
      W.walk(fuel, todo, W.step(world, todo, stay, n <> here), stay, world) : W.Answer}:
  match fuel:
    case 0n:
      %Equal.sym(W.Found, W.lookup(world, n <> here), W.Is{W.Folder{}}, e) :
        {W.walk(0n, W.Name{n} <> todo, W.step_at(_, W.is_last(todo), stay, here, n <> here), stay, world) ==
         W.walk(0n, todo, W.step(world, todo, stay, n <> here), stay, world) : W.Answer}
      {==}
    case 1n+f:
      %Equal.sym(W.Found, W.lookup(world, n <> here), W.Is{W.Folder{}}, e) :
        {W.walk(1n+f, W.Name{n} <> todo, W.step_at(_, W.is_last(todo), stay, here, n <> here), stay, world) ==
         W.walk(1n+f, todo, W.step(world, todo, stay, n <> here), stay, world) : W.Answer}
      {==}

def Laws.through_folders(names, fuel, rest, stay, world, here):
  match names:
    case Nil{}:
      h => {==}
    case +n <> +t:
      h =>
        both(
          {W.lookup(world, n <> here) == W.Is{W.Folder{}} : W.Found},
          Laws.Folders(t, world, n <> here),
          {W.walk(fuel, W.Name{n} <> Laws.path_of(t, rest), W.step(world, W.Name{n} <> Laws.path_of(t, rest), stay, here), stay, world) ==
           W.walk(fuel, rest, W.step(world, rest, stay, Laws.place_of(t, n <> here)), stay, world) : W.Answer},
          h,
          e => more =>
            Equal.trans(W.Answer,
              W.walk(fuel, W.Name{n} <> Laws.path_of(t, rest), W.step(world, W.Name{n} <> Laws.path_of(t, rest), stay, here), stay, world),
              W.walk(fuel, Laws.path_of(t, rest), W.step(world, Laws.path_of(t, rest), stay, n <> here), stay, world),
              W.walk(fuel, rest, W.step(world, rest, stay, Laws.place_of(t, n <> here)), stay, world),
              one_folder(fuel, n, Laws.path_of(t, rest), stay, world, here, e),
              Laws.through_folders(t, fuel, rest, stay, world, n <> here, more)))

# A true fact cannot be false.
def OnlyTrue(b: Bool) -> Type:
  match b:
    case True{}:
      Unit
    case False{}:
      Empty

def no_clash(k: {True{} == False{} : Bool}) -> Empty:
  %k : OnlyTrue(_)
  Unit{}

def from_empty(-P: Type, e: Empty) -> P:
  match e:

# The last name of a path, when it is not a link.
def at_end(
  +found: W.Found, +stay: Bool, +last: Nat, +world: List<&2, W.Row>, +here: List<&2, Nat>
) -> {Laws.is_link(found) == False{} : Bool} ->
     {W.walk(W.hops(), [W.Name{last}], W.step_at(found, True{}, stay, here, last <> here), stay, world) ==
      W.At{last <> here, found} : W.Answer}:
  match found:
    case W.Free{}:
      k => {==}
    case W.Is{W.Folder{}}:
      k => {==}
    case W.Is{W.File{c}}:
      k => {==}
    case W.Is{W.Link{+abs, +target}}:
      k => from_empty(
        {W.walk(W.hops(), [W.Name{last}], W.step_at(W.Is{W.Link{abs, target}}, True{}, stay, here, last <> here), stay, world) ==
         W.At{last <> here, W.Is{W.Link{abs, target}}} : W.Answer},
        no_clash(k))

def Laws.own_place(names, last, found, stay, world):
  h => e => k =>
    Equal.trans(W.Answer,
      W.resolve(world, Laws.path_of(names, [W.Name{last}]), stay),
      W.walk(W.hops(), [W.Name{last}], W.step(world, [W.Name{last}], stay, Laws.place_of(names, Nil{})), stay, world),
      W.At{last <> Laws.place_of(names, Nil{}), found},
      Laws.through_folders(names, W.hops(), [W.Name{last}], stay, world, Nil{}, h),
      (%Equal.sym(W.Found, W.lookup(world, last <> Laws.place_of(names, Nil{})), found, e) :
        {W.walk(W.hops(), [W.Name{last}], W.step_at(_, True{}, stay, Laws.place_of(names, Nil{}), last <> Laws.place_of(names, Nil{})), stay, world) ==
         W.At{last <> Laws.place_of(names, Nil{}), found} : W.Answer}
      at_end(found, stay, last, world, Laws.place_of(names, Nil{}), k)))

# True if a step ends the walk at a link.
def ends_at_link(now: W.Step) -> Bool:
  match now:
    case W.Stop{answer}:
      Laws.leads_to_link(answer)
    case W.Go{here}:
      False{}
    case W.Jump{here, target}:
      False{}

def step_at_safe(
  found: W.Found, last: Bool, +here: List<&2, Nat>, +place: List<&2, Nat>
) -> {ends_at_link(W.step_at(found, last, False{}, here, place)) == False{} : Bool}:
  match found last:
    case W.Free{} True{}:
      {==}
    case W.Free{} False{}:
      {==}
    case W.Is{W.Folder{}} _:
      {==}
    case W.Is{W.File{c}} True{}:
      {==}
    case W.Is{W.File{c}} False{}:
      {==}
    case W.Is{W.Link{abs, target}} True{}:
      {==}
    case W.Is{W.Link{abs, target}} False{}:
      {==}

def step_safe(
  todo: List<&2, W.Part>, +world: List<&2, W.Row>, +here: List<&2, Nat>
) -> {ends_at_link(W.step(world, todo, False{}, here)) == False{} : Bool}:
  match todo:
    case Nil{}:
      {==}
    case W.Up{} <> t:
      {==}
    case W.Name{+n} <> t:
      step_at_safe(W.lookup(world, n <> here), W.is_last(t), here, n <> here)

# The induction. It has the same shape as `walk`: a link makes `fuel` smaller.
def walk_safe(
  fuel: Nat, todo: List<&2, W.Part>, now: W.Step, +world: List<&2, W.Row>
) -> {ends_at_link(now) == False{} : Bool} ->
     {Laws.leads_to_link(W.walk(fuel, todo, now, False{}, world)) == False{} : Bool}:
  match fuel todo now:
    case 0n _ W.Stop{r}:
      k => k
    case 1n+f _ W.Stop{r}:
      k => k
    case 0n Nil{} W.Go{here}:
      k => {==}
    case 1n+f Nil{} W.Go{here}:
      k => {==}
    case 0n p <> +t W.Go{+here}:
      k => walk_safe(0n, t, W.step(world, t, False{}, here), world, step_safe(t, world, here))
    case 1n+f p <> +t W.Go{+here}:
      k => walk_safe(1n+f, t, W.step(world, t, False{}, here), world, step_safe(t, world, here))
    case 0n Nil{} W.Jump{here, target}:
      k => {==}
    case 1n+f Nil{} W.Jump{here, target}:
      k => {==}
    case 0n p <> t W.Jump{here, target}:
      k => {==}
    case 1n+f p <> +t W.Jump{+here, +target}:
      k => walk_safe(
        f, List.append(&2, W.Part, target, t), W.step(world, List.append(&2, W.Part, target, t), False{}, here), world,
        step_safe(List.append(&2, W.Part, target, t), world, here))

def Laws.never_a_link(world, path):
  walk_safe(W.hops(), path, W.step(world, path, False{}, Nil{}), world, step_safe(path, world, Nil{}))
