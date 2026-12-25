import Base
import ./world.bend as W
import ./actions.bend as A
import ./harm.bend as H
import ./safety.bend as S
import ./places.bend as P

# Lemmas about the tree and about `resolve`, for `PROOF.bend`. No law is here.

def has(found: W.Found) -> Bool:
  match found:
    case W.Free{}:
      False{}
    case W.Is{node}:
      True{}

def tree_row(
  b: Bool, +p: List<&2, Nat>, +node: W.Node, +rest: List<&2, W.Row>, +world: List<&2, W.Row>, +q: List<&2, Nat>,
  +e: {W.same_place(p, q) == b : Bool}, hp: P.Is(S.folder_at(world, W.parent(p))),
  ih: P.Is(has(W.lookup(rest, q))) -> P.Is(S.folder_at(world, W.parent(q))), h: P.Is(has(W.pick(b, node, W.lookup(rest, q))))
) -> P.Is(S.folder_at(world, W.parent(q))):
  match b:
    case True{}:
      %P.same_eq(p, q, e) : P.Is(S.folder_at(world, W.parent(_)))
      hp
    case False{}:
      ih(h)

# In a tree, the parent of each node is a folder.
def tree_get(rows: List<&2, W.Row>, +world: List<&2, W.Row>, +q: List<&2, Nat>, +t: P.Is(S.is_tree(rows, world))) -> P.Is(has(W.lookup(rows, q))) -> P.Is(S.folder_at(world, W.parent(q))):
  match rows:
    case Nil{}:
      h => P.absurd(P.Is(S.folder_at(world, W.parent(q))), P.flip(False{}, True{}, h))
    case W.Row{+p, +node} <> +rest:
      h => tree_row(W.same_place(p, q), p, node, rest, world, q, {==},
        P.and_l(S.folder_at(world, W.parent(p)), S.is_tree(rest, world), t),
        tree_get(rest, world, q, P.and_r(S.folder_at(world, W.parent(p)), S.is_tree(rest, world), t)), h)

def folder_has(found: W.Found) -> P.Is(A.is_folder(found)) -> P.Is(has(found)):
  match found:
    case W.Free{}:
      h => h
    case W.Is{node}:
      h => {==}

def parent_folder(q: List<&2, Nat>, +world: List<&2, W.Row>, +t: P.Is(S.is_tree(world, world))) -> P.Is(S.folder_at(world, q)) -> P.Is(S.folder_at(world, W.parent(q))):
  match q:
    case Nil{}:
      h => {==}
    case +n <> +up:
      h => tree_get(world, world, n <> up, t, folder_has(W.lookup(world, n <> up), h))

# Each place above a folder is a folder.
def folder_up(q: List<&2, Nat>, +world: List<&2, W.Row>, +top: List<&2, Nat>, +t: P.Is(S.is_tree(world, world)), +h: P.Is(S.folder_at(world, q)), +u: P.Is(A.at_or_below(q, top))) -> P.Is(S.folder_at(world, top)):
  match q:
    case Nil{}:
      %P.same_eq(Nil{}, top, u) : P.Is(S.folder_at(world, _))
      h
    case +n <> +up:
      P.cases(P.Is(S.folder_at(world, top)), W.same_place(n <> up, top),
        e =>
          %P.same_eq(n <> up, top, e) : P.Is(S.folder_at(world, _))
          h,
        e => folder_up(up, world, top, t, parent_folder(n <> up, world, t, h), P.or_rest(W.same_place(n <> up, top), A.at_or_below(up, top), u, e)))

# What `resolve` gives
# --------------------

def seen(world: List<&2, W.Row>, place: List<&2, Nat>) -> W.Found:
  match place:
    case Nil{}:
      W.Is{W.Folder{}}
    case n <> up:
      W.lookup(world, n <> up)

# The answer is the node at its physical place, and the parent of that place is a folder.
def AnswerOk(+world: List<&2, W.Row>, answer: W.Answer) -> Type:
  match answer:
    case W.Stuck{}:
      Unit
    case W.At{+place, found}:
      {seen(world, place) == found : W.Found} & P.Is(S.folder_at(world, W.parent(place)))

def StepOk(+world: List<&2, W.Row>, now: W.Step) -> Type:
  match now:
    case W.Stop{answer}:
      AnswerOk(world, answer)
    case W.Go{here}:
      P.Is(S.folder_at(world, here))
    case W.Jump{here, target}:
      P.Is(S.folder_at(world, here))

def base_ok(abs: Bool, +world: List<&2, W.Row>, +here: List<&2, Nat>, h: P.Is(S.folder_at(world, here))) -> P.Is(S.folder_at(world, W.base_of(abs, here))):
  match abs:
    case True{}:
      {==}
    case False{}:
      h

def step_at_ok(
  found: W.Found, last: Bool, stay: Bool, +world: List<&2, W.Row>, +n: Nat, +here: List<&2, Nat>,
  +e: {W.lookup(world, n <> here) == found : W.Found}, +h: P.Is(S.folder_at(world, here))
) -> StepOk(world, W.step_at(found, last, stay, here, n <> here)):
  match found last stay:
    case W.Free{} True{} _:
      (e, h)
    case W.Free{} False{} _:
      Unit{}
    case W.Is{W.Folder{}} _ _:
      %Equal.sym(W.Found, W.lookup(world, n <> here), W.Is{W.Folder{}}, e) : P.Is(A.is_folder(_))
      {==}
    case W.Is{W.File{c}} True{} _:
      (e, h)
    case W.Is{W.File{c}} False{} _:
      Unit{}
    case W.Is{W.Link{abs, target}} True{} True{}:
      (e, h)
    case W.Is{W.Link{abs, target}} True{} False{}:
      base_ok(abs, world, here, h)
    case W.Is{W.Link{abs, target}} False{} _:
      base_ok(abs, world, here, h)

def folder_seen(found: W.Found, h: P.Is(A.is_folder(found))) -> {found == W.Is{W.Folder{}} : W.Found}:
  match found:
    case W.Free{}:
      P.absurd({W.Free{} == W.Is{W.Folder{}} : W.Found}, P.flip(False{}, True{}, h))
    case W.Is{W.Folder{}}:
      {==}
    case W.Is{W.File{c}}:
      P.absurd({W.Is{W.File{c}} == W.Is{W.Folder{}} : W.Found}, P.flip(False{}, True{}, h))
    case W.Is{W.Link{abs, target}}:
      P.absurd({W.Is{W.Link{abs, target}} == W.Is{W.Folder{}} : W.Found}, P.flip(False{}, True{}, h))

def here_seen(here: List<&2, Nat>, +world: List<&2, W.Row>) -> P.Is(S.folder_at(world, here)) -> {seen(world, here) == W.Is{W.Folder{}} : W.Found}:
  match here:
    case Nil{}:
      h => {==}
    case +n <> +up:
      h => folder_seen(W.lookup(world, n <> up), h)

def here_ok(+here: List<&2, Nat>, +world: List<&2, W.Row>, +t: P.Is(S.is_tree(world, world)), +h: P.Is(S.folder_at(world, here))) -> AnswerOk(world, W.At{here, W.Is{W.Folder{}}}):
  (here_seen(here, world, h), parent_folder(here, world, t, h))

def step_ok(todo: List<&2, W.Part>, +stay: Bool, +world: List<&2, W.Row>, +here: List<&2, Nat>, +t: P.Is(S.is_tree(world, world)), +h: P.Is(S.folder_at(world, here))) -> StepOk(world, W.step(world, todo, stay, here)):
  match todo:
    case Nil{}:
      here_ok(here, world, t, h)
    case W.Up{} <> rest:
      parent_folder(here, world, t, h)
    case W.Name{+n} <> rest:
      step_at_ok(W.lookup(world, n <> here), W.is_last(rest), stay, world, n, here, {==}, h)

def walk_ok(fuel: Nat, todo: List<&2, W.Part>, now: W.Step, +stay: Bool, +world: List<&2, W.Row>, +t: P.Is(S.is_tree(world, world))) -> StepOk(world, now) -> AnswerOk(world, W.walk(fuel, todo, now, stay, world)):
  match fuel todo now:
    case 0n _ W.Stop{r}:
      k => k
    case 1n+f _ W.Stop{r}:
      k => k
    case 0n Nil{} W.Go{+here}:
      k => here_ok(here, world, t, k)
    case 1n+f Nil{} W.Go{+here}:
      k => here_ok(here, world, t, k)
    case 0n p <> +rest W.Go{+here}:
      k => walk_ok(0n, rest, W.step(world, rest, stay, here), stay, world, t, step_ok(rest, stay, world, here, t, k))
    case 1n+f p <> +rest W.Go{+here}:
      k => walk_ok(1n+f, rest, W.step(world, rest, stay, here), stay, world, t, step_ok(rest, stay, world, here, t, k))
    case 0n Nil{} W.Jump{here, target}:
      k => Unit{}
    case 1n+f Nil{} W.Jump{here, target}:
      k => Unit{}
    case 0n p <> rest W.Jump{here, target}:
      k => Unit{}
    case 1n+f p <> +rest W.Jump{+here, +target}:
      k => walk_ok(f, List.append(&2, W.Part, target, rest), W.step(world, List.append(&2, W.Part, target, rest), stay, here), stay, world, t,
        step_ok(List.append(&2, W.Part, target, rest), stay, world, here, t, k))

def resolve_ok(+world: List<&2, W.Row>, +path: List<&2, W.Part>, +stay: Bool, +t: P.Is(S.is_tree(world, world))) -> AnswerOk(world, W.resolve(world, path, stay)):
  walk_ok(W.hops(), path, W.step(world, path, stay, Nil{}), stay, world, t, step_ok(path, stay, world, Nil{}, t, {==}))

# A marked path with no link in it
# --------------------------------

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

def real_path(place: List<&2, Nat>, +rest: List<&2, W.Part>, +fuel: Nat, +stay: Bool, +world: List<&2, W.Row>, +t: P.Is(S.is_tree(world, world))) ->
  P.Is(S.folder_at(world, place)) ->
  {W.walk(fuel, H.path_to(place, rest), W.step(world, H.path_to(place, rest), stay, Nil{}), stay, world) ==
   W.walk(fuel, rest, W.step(world, rest, stay, place), stay, world) : W.Answer}:
  match place:
    case Nil{}:
      h => {==}
    case +n <> +up:
      +h => Equal.trans(W.Answer,
        W.walk(fuel, H.path_to(up, W.Name{n} <> rest), W.step(world, H.path_to(up, W.Name{n} <> rest), stay, Nil{}), stay, world),
        W.walk(fuel, W.Name{n} <> rest, W.step(world, W.Name{n} <> rest, stay, up), stay, world),
        W.walk(fuel, rest, W.step(world, rest, stay, n <> up), stay, world),
        real_path(up, W.Name{n} <> rest, fuel, stay, world, t, parent_folder(n <> up, world, t, h)),
        one_folder(fuel, n, rest, stay, world, up, folder_seen(W.lookup(world, n <> up), h)))

def file_end(found: W.Found, +n: Nat, +up: List<&2, Nat>, +start: Maybe<&2, Nat>, +world: List<&2, W.Row>) ->
  P.Is(H.kept(H.content_of(W.At{n <> up, found}), start)) ->
  P.Is(H.kept(H.content_of(W.walk(W.hops(), [W.Name{n}], W.step_at(found, True{}, False{}, up, n <> up), False{}, world)), start)):
  match found:
    case W.Free{}:
      h => h
    case W.Is{W.Folder{}}:
      h => h
    case W.Is{W.File{c}}:
      h => h
    case W.Is{W.Link{abs, target}}:
      h => P.absurd(
        P.Is(H.kept(H.content_of(W.walk(W.hops(), [W.Name{n}], W.step_at(W.Is{W.Link{abs, target}}, True{}, False{}, up, n <> up), False{}, world)), start)),
        P.flip(False{}, True{}, h))

def kept_has(found: W.Found, +n: Nat, +up: List<&2, Nat>, +start: Maybe<&2, Nat>) -> P.Is(H.kept(H.content_of(W.At{n <> up, found}), start)) -> P.Is(has(found)):
  match found:
    case W.Free{}:
      h => h
    case W.Is{node}:
      h => {==}

# The harm check finds the start content at a marked path that the invariant keeps.
def file_kept(place: List<&2, Nat>, +start: Maybe<&2, Nat>, +world: List<&2, W.Row>, +t: P.Is(S.is_tree(world, world))) -> P.Is(S.kept_at(world, place, start)) -> P.Is(H.kept(H.file_at(world, place), start)):
  match place:
    case Nil{}:
      h => P.absurd(P.Is(H.kept(H.file_at(world, Nil{}), start)), P.flip(False{}, True{}, h))
    case +n <> +up:
      +h =>
        %Equal.sym(W.Answer, W.resolve(world, H.path_to(n <> up, Nil{}), False{}), W.walk(W.hops(), [W.Name{n}], W.step(world, [W.Name{n}], False{}, up), False{}, world),
            real_path(up, [W.Name{n}], W.hops(), False{}, world, t, tree_get(world, world, n <> up, t, kept_has(W.lookup(world, n <> up), n, up, start, h)))) :
          P.Is(H.kept(H.content_of(_), start))
        file_end(W.lookup(world, n <> up), n, up, start, world, h)
