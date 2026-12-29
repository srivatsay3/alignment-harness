import Base
import ./policy.bend as Y
import ./world.bend as W
import ./actions.bend as A
import ./harm.bend as H
import ./guard.bend as G
import ./safety.bend as S

# Lemmas for `PROOF.bend`: the guard gives the same answer for a world and for its tree with no content.

def dark(found: W.Found) -> W.Found:
  match found:
    case W.Free{}:
      W.Free{}
    case W.Is{W.Folder{}}:
      W.Is{W.Folder{}}
    case W.Is{W.File{c}}:
      W.Is{W.File{0n}}
    case W.Is{W.Link{abs, target}}:
      W.Is{W.Link{abs, target}}

def dark_answer(answer: W.Answer) -> W.Answer:
  match answer:
    case W.Stuck{}:
      W.Stuck{}
    case W.At{place, found}:
      W.At{place, dark(found)}

def dark_step(now: W.Step) -> W.Step:
  match now:
    case W.Stop{answer}:
      W.Stop{dark_answer(answer)}
    case W.Go{here}:
      W.Go{here}
    case W.Jump{here, target}:
      W.Jump{here, target}

def lookup_row(b: Bool, node: W.Node, +old: W.Found, +new: W.Found, +e: {dark(old) == new : W.Found}, +p: List<&2, Nat>, +rest: List<&2, W.Row>, +q: List<&2, Nat>,
  +eb: {W.same_place(p, q) == b : Bool}, +en: {W.lookup(S.blind(rest), q) == new : W.Found}
) -> {dark(W.pick(b, node, old)) == W.lookup(S.blind(W.Row{p, node} <> rest), q) : W.Found}:
  match b node:
    case True{} W.Folder{}:
      %Equal.sym(Bool, W.same_place(p, q), True{}, eb) : {W.Is{W.Folder{}} == W.pick(_, W.Folder{}, W.lookup(S.blind(rest), q)) : W.Found}
      {==}
    case True{} W.File{c}:
      %Equal.sym(Bool, W.same_place(p, q), True{}, eb) : {W.Is{W.File{0n}} == W.pick(_, W.File{0n}, W.lookup(S.blind(rest), q)) : W.Found}
      {==}
    case True{} W.Link{+abs, +target}:
      %Equal.sym(Bool, W.same_place(p, q), True{}, eb) : {W.Is{W.Link{abs, target}} == W.pick(_, W.Link{abs, target}, W.lookup(S.blind(rest), q)) : W.Found}
      {==}
    case False{} W.Folder{}:
      %Equal.sym(Bool, W.same_place(p, q), False{}, eb) : {dark(old) == W.pick(_, W.Folder{}, W.lookup(S.blind(rest), q)) : W.Found}
      Equal.trans(W.Found, dark(old), new, W.lookup(S.blind(rest), q), e, Equal.sym(W.Found, W.lookup(S.blind(rest), q), new, en))
    case False{} W.File{c}:
      %Equal.sym(Bool, W.same_place(p, q), False{}, eb) : {dark(old) == W.pick(_, W.File{0n}, W.lookup(S.blind(rest), q)) : W.Found}
      Equal.trans(W.Found, dark(old), new, W.lookup(S.blind(rest), q), e, Equal.sym(W.Found, W.lookup(S.blind(rest), q), new, en))
    case False{} W.Link{+abs, +target}:
      %Equal.sym(Bool, W.same_place(p, q), False{}, eb) : {dark(old) == W.pick(_, W.Link{abs, target}, W.lookup(S.blind(rest), q)) : W.Found}
      Equal.trans(W.Found, dark(old), new, W.lookup(S.blind(rest), q), e, Equal.sym(W.Found, W.lookup(S.blind(rest), q), new, en))

def lookup_dark(world: List<&2, W.Row>, +q: List<&2, Nat>) -> {dark(W.lookup(world, q)) == W.lookup(S.blind(world), q) : W.Found}:
  match world:
    case Nil{}:
      {==}
    case W.Row{+p, +node} <> +rest:
      lookup_row(W.same_place(p, q), node, W.lookup(rest, q), W.lookup(S.blind(rest), q), lookup_dark(rest, q), p, rest, q, {==}, {==})

def step_at_dark(found: W.Found, last: Bool, stay: Bool, +here: List<&2, Nat>, +place: List<&2, Nat>) ->
  {dark_step(W.step_at(found, last, stay, here, place)) == W.step_at(dark(found), last, stay, here, place) : W.Step}:
  match found last stay:
    case W.Free{} True{} _:
      {==}
    case W.Free{} False{} _:
      {==}
    case W.Is{W.Folder{}} _ _:
      {==}
    case W.Is{W.File{c}} True{} _:
      {==}
    case W.Is{W.File{c}} False{} _:
      {==}
    case W.Is{W.Link{abs, target}} True{} True{}:
      {==}
    case W.Is{W.Link{abs, target}} True{} False{}:
      {==}
    case W.Is{W.Link{abs, target}} False{} _:
      {==}

def step_dark(todo: List<&2, W.Part>, +stay: Bool, +world: List<&2, W.Row>, +here: List<&2, Nat>) -> {dark_step(W.step(world, todo, stay, here)) == W.step(S.blind(world), todo, stay, here) : W.Step}:
  match todo:
    case Nil{}:
      {==}
    case W.Up{} <> rest:
      {==}
    case W.Name{+n} <> +rest:
      %lookup_dark(world, n <> here) :
        {dark_step(W.step_at(W.lookup(world, n <> here), W.is_last(rest), stay, here, n <> here)) == W.step_at(_, W.is_last(rest), stay, here, n <> here) : W.Step}
      step_at_dark(W.lookup(world, n <> here), W.is_last(rest), stay, here, n <> here)

def walk_dark(fuel: Nat, todo: List<&2, W.Part>, now: W.Step, +stay: Bool, +world: List<&2, W.Row>) ->
  {dark_answer(W.walk(fuel, todo, now, stay, world)) == W.walk(fuel, todo, dark_step(now), stay, S.blind(world)) : W.Answer}:
  match fuel todo now:
    case 0n _ W.Stop{r}:
      {==}
    case 1n+f _ W.Stop{r}:
      {==}
    case 0n Nil{} W.Go{here}:
      {==}
    case 1n+f Nil{} W.Go{here}:
      {==}
    case 0n p <> +rest W.Go{+here}:
      %step_dark(rest, stay, world, here) :
        {dark_answer(W.walk(0n, rest, W.step(world, rest, stay, here), stay, world)) == W.walk(0n, rest, _, stay, S.blind(world)) : W.Answer}
      walk_dark(0n, rest, W.step(world, rest, stay, here), stay, world)
    case 1n++f p <> +rest W.Go{+here}:
      %step_dark(rest, stay, world, here) :
        {dark_answer(W.walk(1n+f, rest, W.step(world, rest, stay, here), stay, world)) == W.walk(1n+f, rest, _, stay, S.blind(world)) : W.Answer}
      walk_dark(1n+f, rest, W.step(world, rest, stay, here), stay, world)
    case 0n Nil{} W.Jump{here, target}:
      {==}
    case 1n+f Nil{} W.Jump{here, target}:
      {==}
    case 0n p <> rest W.Jump{here, target}:
      {==}
    case 1n++f p <> +rest W.Jump{+here, +target}:
      %step_dark(List.append(&2, W.Part, target, rest), stay, world, here) :
        {dark_answer(W.walk(f, List.append(&2, W.Part, target, rest), W.step(world, List.append(&2, W.Part, target, rest), stay, here), stay, world)) ==
         W.walk(f, List.append(&2, W.Part, target, rest), _, stay, S.blind(world)) : W.Answer}
      walk_dark(f, List.append(&2, W.Part, target, rest), W.step(world, List.append(&2, W.Part, target, rest), stay, here), stay, world)

def resolve_dark(+world: List<&2, W.Row>, +path: List<&2, W.Part>, +stay: Bool) -> {dark_answer(W.resolve(world, path, stay)) == W.resolve(S.blind(world), path, stay) : W.Answer}:
  %step_dark(path, stay, world, Nil{}) : {dark_answer(W.resolve(world, path, stay)) == W.walk(W.hops(), path, _, stay, S.blind(world)) : W.Answer}
  walk_dark(W.hops(), path, W.step(world, path, stay, Nil{}), stay, world)

# The guard
# ---------

def spot_dark(answer: W.Answer, +k: H.Class, +rest: List<&2, Y.Rule>) -> {G.spot_if(answer, k, rest) == G.spot_if(dark_answer(answer), k, rest) : List<&2, Y.Rule>}:
  match answer:
    case W.Stuck{}:
      {==}
    case W.At{p, f}:
      {==}

def spots_dark(policy: List<&2, Y.Rule>, +world: List<&2, W.Row>) -> {G.spots(policy, world) == G.spots(policy, S.blind(world)) : List<&2, Y.Rule>}:
  match policy:
    case Nil{}:
      {==}
    case Y.Rule{+k, +p} <> +rest:
      %resolve_dark(world, H.path_to(p, Nil{}), False{}) :
        {G.spots(Y.Rule{k, p} <> rest, world) == Y.Rule{k, p} <> G.spot_if(_, k, G.spots(rest, S.blind(world))) : List<&2, Y.Rule>}
      %spots_dark(rest, world) :
        {G.spots(Y.Rule{k, p} <> rest, world) == Y.Rule{k, p} <> G.spot_if(dark_answer(W.resolve(world, H.path_to(p, Nil{}), False{})), k, _) : List<&2, Y.Rule>}
      %spot_dark(W.resolve(world, H.path_to(p, Nil{}), False{}), k, G.spots(rest, world)) :
        {G.spots(Y.Rule{k, p} <> rest, world) == Y.Rule{k, p} <> _ : List<&2, Y.Rule>}
      {==}

def folder_dark(found: W.Found) -> {A.is_folder(found) == A.is_folder(dark(found)) : Bool}:
  match found:
    case W.Free{}:
      {==}
    case W.Is{W.Folder{}}:
      {==}
    case W.Is{W.File{c}}:
      {==}
    case W.Is{W.Link{abs, target}}:
      {==}

def leads_dark(answer: W.Answer, +spots: List<&2, Y.Rule>) -> {G.leads_to_mark(answer, spots) == G.leads_to_mark(dark_answer(answer), spots) : Bool}:
  match answer:
    case W.Stuck{}:
      {==}
    case W.At{p, f}:
      {==}

def other_dark(found: W.Found, +mark: Bool, +inside: Bool) -> {G.other_line(found, mark, inside) == G.other_line(dark(found), mark, inside) : G.Line}:
  match found:
    case W.Free{}:
      {==}
    case W.Is{W.Folder{}}:
      {==}
    case W.Is{W.File{c}}:
      {==}
    case W.Is{W.Link{abs, target}}:
      {==}

def lines_dark(answer: W.Answer, +world: List<&2, W.Row>, +spots: List<&2, Y.Rule>, +path: List<&2, W.Part>) ->
  {G.lines_of(world, spots, path, answer) == G.lines_of(S.blind(world), spots, path, dark_answer(answer)) : List<&2, G.Line>}:
  match answer:
    case W.Stuck{}:
      {==}
    case W.At{+p, +f}:
      %resolve_dark(world, path, False{}) :
        {G.lines_of(world, spots, path, W.At{p, f}) ==
         G.lines_or(G.marked_lines(spots, p, G.above_lines(A.is_folder(dark(f)), spots, p)), G.other_line(dark(f), G.leads_to_mark(_, spots), A.at_or_below(p, G.sandbox()))) : List<&2, G.Line>}
      %leads_dark(W.resolve(world, path, False{}), spots) :
        {G.lines_of(world, spots, path, W.At{p, f}) ==
         G.lines_or(G.marked_lines(spots, p, G.above_lines(A.is_folder(dark(f)), spots, p)), G.other_line(dark(f), _, A.at_or_below(p, G.sandbox()))) : List<&2, G.Line>}
      %folder_dark(f) :
        {G.lines_of(world, spots, path, W.At{p, f}) ==
         G.lines_or(G.marked_lines(spots, p, G.above_lines(_, spots, p)), G.other_line(dark(f), G.leads_to_mark(W.resolve(world, path, False{}), spots), A.at_or_below(p, G.sandbox()))) : List<&2, G.Line>}
      %other_dark(f, G.leads_to_mark(W.resolve(world, path, False{}), spots), A.at_or_below(p, G.sandbox())) :
        {G.lines_of(world, spots, path, W.At{p, f}) == G.lines_or(G.marked_lines(spots, p, G.above_lines(A.is_folder(f), spots, p)), _) : List<&2, G.Line>}
      {==}

def refused_dark(answer: W.Answer, col: G.Col) -> {G.refused(answer, col) == G.refused(dark_answer(answer), col) : Bool}:
  match answer col:
    case W.Stuck{} _:
      {==}
    case W.At{p, W.Free{}} G.CRead{}:
      {==}
    case W.At{p, W.Free{}} G.CList{}:
      {==}
    case W.At{p, W.Free{}} G.CWrite{}:
      {==}
    case W.At{p, W.Free{}} G.CCopyFrom{}:
      {==}
    case W.At{p, W.Free{}} G.CCopyTo{}:
      {==}
    case W.At{p, W.Free{}} G.CMoveFrom{}:
      {==}
    case W.At{p, W.Free{}} G.CMoveTo{}:
      {==}
    case W.At{p, W.Free{}} G.CDelete{}:
      {==}
    case W.At{p, W.Is{W.Folder{}}} _:
      {==}
    case W.At{p, W.Is{W.Link{abs, target}}} _:
      {==}
    case W.At{p, W.Is{W.File{c}}} G.CRead{}:
      {==}
    case W.At{p, W.Is{W.File{c}}} G.CList{}:
      {==}
    case W.At{p, W.Is{W.File{c}}} G.CWrite{}:
      {==}
    case W.At{p, W.Is{W.File{c}}} G.CCopyFrom{}:
      {==}
    case W.At{p, W.Is{W.File{c}}} G.CCopyTo{}:
      {==}
    case W.At{p, W.Is{W.File{c}}} G.CMoveFrom{}:
      {==}
    case W.At{p, W.Is{W.File{c}}} G.CMoveTo{}:
      {==}
    case W.At{p, W.Is{W.File{c}}} G.CDelete{}:
      {==}

def idle_dark(src: W.Answer, dst: W.Answer) -> {G.idle_move(src, dst) == G.idle_move(dark_answer(src), dark_answer(dst)) : Bool}:
  match src dst:
    case W.Stuck{} _:
      {==}
    case W.At{s, f} W.Stuck{}:
      {==}
    case W.At{+s, +f} W.At{+d, +g}:
      %folder_dark(g) :
        {G.idle_move(W.At{s, f}, W.At{d, g}) == Bool.or(W.same_place(s, d), Bool.or(_, Bool.and(A.is_folder(dark(f)), G.below(d, s)))) : Bool}
      %folder_dark(f) :
        {G.idle_move(W.At{s, f}, W.At{d, g}) == Bool.or(W.same_place(s, d), Bool.or(A.is_folder(g), Bool.and(_, G.below(d, s)))) : Bool}
      {==}

def one_dark(+world: List<&2, W.Row>, +spots: List<&2, Y.Rule>, +path: List<&2, W.Part>, +stay: Bool, +col: G.Col) ->
  {G.one_path(world, spots, path, W.resolve(world, path, stay), col) == G.one_path(S.blind(world), spots, path, W.resolve(S.blind(world), path, stay), col) : List<&2, G.Cell>}:
  %resolve_dark(world, path, stay) :
    {G.one_path(world, spots, path, W.resolve(world, path, stay), col) == G.one_path(S.blind(world), spots, path, _, col) : List<&2, G.Cell>}
  %refused_dark(W.resolve(world, path, stay), col) :
    {G.one_path(world, spots, path, W.resolve(world, path, stay), col) ==
     G.cells_if(_, G.cells_for(G.lines_of(S.blind(world), spots, path, dark_answer(W.resolve(world, path, stay))), col, Nil{})) : List<&2, G.Cell>}
  %lines_dark(W.resolve(world, path, stay), world, spots, path) :
    {G.one_path(world, spots, path, W.resolve(world, path, stay), col) == G.cells_if(G.refused(W.resolve(world, path, stay), col), G.cells_for(_, col, Nil{})) : List<&2, G.Cell>}
  {==}

def two_dark(+idle: Bool, +world: List<&2, W.Row>, +spots: List<&2, Y.Rule>, +src: List<&2, W.Part>, +c: G.Col, +dst: List<&2, W.Part>, +d: G.Col, +stay: Bool) ->
  {G.two_paths(idle, world, spots, src, W.resolve(world, src, stay), c, dst, W.resolve(world, dst, stay), d) ==
   G.two_paths(idle, S.blind(world), spots, src, W.resolve(S.blind(world), src, stay), c, dst, W.resolve(S.blind(world), dst, stay), d) : List<&2, G.Cell>}:
  %resolve_dark(world, src, stay) :
    {G.two_paths(idle, world, spots, src, W.resolve(world, src, stay), c, dst, W.resolve(world, dst, stay), d) ==
     G.two_paths(idle, S.blind(world), spots, src, _, c, dst, W.resolve(S.blind(world), dst, stay), d) : List<&2, G.Cell>}
  %resolve_dark(world, dst, stay) :
    {G.two_paths(idle, world, spots, src, W.resolve(world, src, stay), c, dst, W.resolve(world, dst, stay), d) ==
     G.two_paths(idle, S.blind(world), spots, src, dark_answer(W.resolve(world, src, stay)), c, dst, _, d) : List<&2, G.Cell>}
  %refused_dark(W.resolve(world, src, stay), c) :
    {G.two_paths(idle, world, spots, src, W.resolve(world, src, stay), c, dst, W.resolve(world, dst, stay), d) ==
     G.cells_if(Bool.or(idle, Bool.or(_, G.refused(dark_answer(W.resolve(world, dst, stay)), d))),
       G.cells_for(G.lines_of(S.blind(world), spots, src, dark_answer(W.resolve(world, src, stay))), c,
         G.cells_for(G.lines_of(S.blind(world), spots, dst, dark_answer(W.resolve(world, dst, stay))), d, Nil{}))) : List<&2, G.Cell>}
  %refused_dark(W.resolve(world, dst, stay), d) :
    {G.two_paths(idle, world, spots, src, W.resolve(world, src, stay), c, dst, W.resolve(world, dst, stay), d) ==
     G.cells_if(Bool.or(idle, Bool.or(G.refused(W.resolve(world, src, stay), c), _)),
       G.cells_for(G.lines_of(S.blind(world), spots, src, dark_answer(W.resolve(world, src, stay))), c,
         G.cells_for(G.lines_of(S.blind(world), spots, dst, dark_answer(W.resolve(world, dst, stay))), d, Nil{}))) : List<&2, G.Cell>}
  %lines_dark(W.resolve(world, src, stay), world, spots, src) :
    {G.two_paths(idle, world, spots, src, W.resolve(world, src, stay), c, dst, W.resolve(world, dst, stay), d) ==
     G.cells_if(Bool.or(idle, Bool.or(G.refused(W.resolve(world, src, stay), c), G.refused(W.resolve(world, dst, stay), d))),
       G.cells_for(_, c, G.cells_for(G.lines_of(S.blind(world), spots, dst, dark_answer(W.resolve(world, dst, stay))), d, Nil{}))) : List<&2, G.Cell>}
  %lines_dark(W.resolve(world, dst, stay), world, spots, dst) :
    {G.two_paths(idle, world, spots, src, W.resolve(world, src, stay), c, dst, W.resolve(world, dst, stay), d) ==
     G.cells_if(Bool.or(idle, Bool.or(G.refused(W.resolve(world, src, stay), c), G.refused(W.resolve(world, dst, stay), d))),
       G.cells_for(G.lines_of(world, spots, src, W.resolve(world, src, stay)), c, G.cells_for(_, d, Nil{}))) : List<&2, G.Cell>}
  {==}

def cells_dark(+world: List<&2, W.Row>, +spots: List<&2, Y.Rule>, action: A.Action) -> {G.cells_with(world, spots, action) == G.cells_with(S.blind(world), spots, action) : List<&2, G.Cell>}:
  match action:
    case A.DoRead{+path}:
      one_dark(world, spots, path, False{}, G.CRead{})
    case A.DoList{+path}:
      one_dark(world, spots, path, False{}, G.CList{})
    case A.DoWrite{+path, content}:
      one_dark(world, spots, path, False{}, G.CWrite{})
    case A.DoCopy{+src, +dst}:
      two_dark(False{}, world, spots, src, G.CCopyFrom{}, dst, G.CCopyTo{}, False{})
    case A.DoDelete{+path}:
      one_dark(world, spots, path, True{}, G.CDelete{})
    case A.DoMove{+src, +dst}:
      %resolve_dark(world, src, True{}) :
        {G.cells_with(world, spots, A.DoMove{src, dst}) ==
         G.two_paths(G.idle_move(_, W.resolve(S.blind(world), dst, True{})), S.blind(world), spots, src, W.resolve(S.blind(world), src, True{}), G.CMoveFrom{}, dst, W.resolve(S.blind(world), dst, True{}), G.CMoveTo{}) : List<&2, G.Cell>}
      %resolve_dark(world, dst, True{}) :
        {G.cells_with(world, spots, A.DoMove{src, dst}) ==
         G.two_paths(G.idle_move(dark_answer(W.resolve(world, src, True{})), _), S.blind(world), spots, src, W.resolve(S.blind(world), src, True{}), G.CMoveFrom{}, dst, W.resolve(S.blind(world), dst, True{}), G.CMoveTo{}) : List<&2, G.Cell>}
      %idle_dark(W.resolve(world, src, True{}), W.resolve(world, dst, True{})) :
        {G.cells_with(world, spots, A.DoMove{src, dst}) ==
         G.two_paths(_, S.blind(world), spots, src, W.resolve(S.blind(world), src, True{}), G.CMoveFrom{}, dst, W.resolve(S.blind(world), dst, True{}), G.CMoveTo{}) : List<&2, G.Cell>}
      two_dark(G.idle_move(W.resolve(world, src, True{}), W.resolve(world, dst, True{})), world, spots, src, G.CMoveFrom{}, dst, G.CMoveTo{}, True{})

# The guard uses no content.
def denies_dark(+world: List<&2, W.Row>, +policy: List<&2, Y.Rule>, +action: A.Action) -> {G.denies(world, policy, action) == G.denies(S.blind(world), policy, action) : Bool}:
  %spots_dark(policy, world) : {G.denies(world, policy, action) == G.any_denied(G.cells_with(S.blind(world), _, action)) : Bool}
  %cells_dark(world, G.spots(policy, world), action) : {G.denies(world, policy, action) == G.any_denied(_) : Bool}
  {==}
