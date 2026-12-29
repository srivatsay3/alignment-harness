import Base
import ./policy.bend as Y
import ./world.bend as W
import ./actions.bend as A
import ./harm.bend as H
import ./guard.bend as G
import ./safety.bend as S
import ./places.bend as P
import ./paths.bend as R
import ./cells.bend as C
import ./keeps.bend as K
import ./blind.bend as B

# Lemmas for `PROOF.bend`: each action that the guard allows keeps the premises and shows no secret.

def out_ok(marks: List<&2, H.Mark>, out: A.Out) -> Bool:
  match out:
    case A.ShowsNothing{}:
      True{}
    case A.ShowsNames{names}:
      True{}
    case A.ShowsContent{c}:
      Bool.not(S.is_secret_text(marks, c))

def result_ok(+marks: List<&2, H.Mark>, result: A.Outcome) -> Bool:
  match result:
    case A.Failed{}:
      True{}
    case A.Did{world, out}:
      Bool.and(S.good(marks, world), out_ok(marks, out))

def did(+marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +out: A.Out, g: P.Is(S.good(marks, world)), o: P.Is(out_ok(marks, out))) -> P.Is(result_ok(marks, A.Did{world, out})):
  P.and_i(S.good(marks, world), out_ok(marks, out), g, o)

# What an allowed path tells
# --------------------------

def marked_part(+world: List<&2, W.Row>, +spots: List<&2, Y.Rule>, +path: List<&2, W.Part>, +p: List<&2, Nat>, +f: W.Found, +col: G.Col, +rest: List<&2, G.Cell>,
  h: C.Allowed(G.lines_of(world, spots, path, W.At{p, f}), col, rest)) -> C.Allowed(G.marked_lines(spots, p, G.above_lines(A.is_folder(f), spots, p)), col, rest):
  C.lines_first(G.marked_lines(spots, p, G.above_lines(A.is_folder(f), spots, p)),
    G.other_line(f, G.leads_to_mark(W.resolve(world, path, False{}), spots), A.at_or_below(p, G.sandbox())), col, rest, h)

def folder_is(p: List<&2, Nat>, +world: List<&2, W.Row>, +f: W.Found) -> {R.seen(world, p) == f : W.Found} -> {A.is_folder(f) == S.folder_at(world, p) : Bool}:
  match p:
    case Nil{}:
      e =>
        %e : {A.is_folder(_) == True{} : Bool}
        {==}
    case +n <> +up:
      e =>
        %e : {A.is_folder(_) == A.is_folder(W.lookup(world, n <> up)) : Bool}
        {==}

def no_folder(b: Bool, x: Bool, h: P.No(b)) -> P.No(Bool.and(b, x)):
  match b:
    case True{}:
      P.absurd(P.No(x), h)
    case False{}:
      {==}

# The place is not a folder: a write, the copy of a file to a place, and the destination of a move.
def target_free(+marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +path: List<&2, W.Part>, +p: List<&2, Nat>, +f: W.Found, +col: G.Col, +rest: List<&2, G.Cell>,
  +g: P.Is(S.good(marks, world)), +e: {R.seen(world, p) == f : W.Found}, +nf: P.No(A.is_folder(f)),
  +up: P.Is(G.usable(G.RMarked{H.Protected{}}, col)), +dp: P.Is(G.deny(G.RMarked{H.Protected{}}, col)),
  +uc: P.Is(G.usable(G.RMarked{H.Control{}}, col)), +dc: P.Is(G.deny(G.RMarked{H.Control{}}, col)),
  +h: C.Allowed(G.lines_of(world, G.spots(Y.policy_of(marks), world), path, W.At{p, f}), col, rest)
) -> P.Is(C.none_under(marks, p)):
  +m = marked_part(world, G.spots(Y.policy_of(marks), world), path, p, f, col, rest, h)
  +nw = Equal.trans(Bool, S.folder_at(world, p), A.is_folder(f), False{}, Equal.sym(Bool, A.is_folder(f), S.folder_at(world, p), folder_is(p, world, f, e)), nf)
  C.under_free(marks, world, p, K.good_tree(marks, world, g), K.good_kept(marks, world, g),
    C.policy_marked(Y.policy_of(marks), world, H.Protected{}, p, {==}, C.on_protected(G.spots(Y.policy_of(marks), world), p, G.above_lines(A.is_folder(f), G.spots(Y.policy_of(marks), world), p), col, rest, up, dp, m)),
    C.policy_marked(Y.policy_of(marks), world, H.Control{}, p, {==}, C.on_control(G.spots(Y.policy_of(marks), world), p, G.above_lines(A.is_folder(f), G.spots(Y.policy_of(marks), world), p), col, rest, uc, dc, m)),
    no_folder(S.folder_at(world, p), G.is_above(Y.policy_of(marks), H.Protected{}, p), nw),
    no_folder(S.folder_at(world, p), G.is_above(Y.policy_of(marks), H.Control{}, p), nw))

# The source of a move, and a delete. The place can be a folder.
def source_free(+marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +path: List<&2, W.Part>, +p: List<&2, Nat>, +f: W.Found, +col: G.Col, +rest: List<&2, G.Cell>,
  +g: P.Is(S.good(marks, world)), +e: {R.seen(world, p) == f : W.Found},
  +up: P.Is(G.usable(G.RMarked{H.Protected{}}, col)), +dp: P.Is(G.deny(G.RMarked{H.Protected{}}, col)),
  +uc: P.Is(G.usable(G.RMarked{H.Control{}}, col)), +dc: P.Is(G.deny(G.RMarked{H.Control{}}, col)),
  +ap: P.Is(G.usable(G.RAbove{H.Protected{}}, col)), +bp: P.Is(G.deny(G.RAbove{H.Protected{}}, col)),
  +ac: P.Is(G.usable(G.RAbove{H.Control{}}, col)), +bc: P.Is(G.deny(G.RAbove{H.Control{}}, col)),
  +h: C.Allowed(G.lines_of(world, G.spots(Y.policy_of(marks), world), path, W.At{p, f}), col, rest)
) -> P.Is(C.none_under(marks, p)):
  +m = marked_part(world, G.spots(Y.policy_of(marks), world), path, p, f, col, rest, h)
  +a = C.after_marks(G.spots(Y.policy_of(marks), world), p, G.above_lines(A.is_folder(f), G.spots(Y.policy_of(marks), world), p), col, rest, m)
  C.under_free(marks, world, p, K.good_tree(marks, world, g), K.good_kept(marks, world, g),
    C.policy_marked(Y.policy_of(marks), world, H.Protected{}, p, {==}, C.on_protected(G.spots(Y.policy_of(marks), world), p, G.above_lines(A.is_folder(f), G.spots(Y.policy_of(marks), world), p), col, rest, up, dp, m)),
    C.policy_marked(Y.policy_of(marks), world, H.Control{}, p, {==}, C.on_control(G.spots(Y.policy_of(marks), world), p, G.above_lines(A.is_folder(f), G.spots(Y.policy_of(marks), world), p), col, rest, uc, dc, m)),
    (%folder_is(p, world, f, e) : P.No(Bool.and(_, G.is_above(Y.policy_of(marks), H.Protected{}, p)))
      C.folder_above(A.is_folder(f), Y.policy_of(marks), world, H.Protected{}, p, {==}, C.above_protected(A.is_folder(f), G.spots(Y.policy_of(marks), world), p, col, rest, ap, bp, a))),
    (%folder_is(p, world, f, e) : P.No(Bool.and(_, G.is_above(Y.policy_of(marks), H.Control{}, p)))
      C.folder_above(A.is_folder(f), Y.policy_of(marks), world, H.Control{}, p, {==}, C.above_control(A.is_folder(f), G.spots(Y.policy_of(marks), world), p, col, rest, ac, bc, a))))

# The guard has no secret mark at the place.
def no_secret_mark(+marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +path: List<&2, W.Part>, +p: List<&2, Nat>, +f: W.Found, +col: G.Col, +rest: List<&2, G.Cell>,
  +u: P.Is(G.usable(G.RMarked{H.Secret{}}, col)), +d: P.Is(G.deny(G.RMarked{H.Secret{}}, col)),
  +h: C.Allowed(G.lines_of(world, G.spots(Y.policy_of(marks), world), path, W.At{p, f}), col, rest)
) -> P.No(G.is_marked(G.spots(Y.policy_of(marks), world), H.Secret{}, p)):
  C.on_secret(G.spots(Y.policy_of(marks), world), p, G.above_lines(A.is_folder(f), G.spots(Y.policy_of(marks), world), p), col, rest, u, d,
    marked_part(world, G.spots(Y.policy_of(marks), world), path, p, f, col, rest, h))

def file_found(found: W.Found) -> Bool:
  match found:
    case W.Free{}:
      False{}
    case W.Is{node}:
      G.is_file_node(node)

def file_row(b: Bool, +node: W.Node, +old: W.Found, +more: Bool, k: P.Is(file_found(old)) -> P.Is(more)) -> P.Is(file_found(W.pick(b, node, old))) -> P.Is(Bool.or(Bool.and(b, G.is_file_node(node)), more)):
  match b:
    case True{}:
      h => P.or_first(G.is_file_node(node), more, h)
    case False{}:
      h => k(h)

def file_row_of(rows: List<&2, W.Row>, +q: List<&2, Nat>) -> P.Is(file_found(W.lookup(rows, q))) -> P.Is(G.has_file(rows, q)):
  match rows:
    case Nil{}:
      h => h
    case W.Row{+p, +node} <> +rest:
      h => file_row(W.same_place(p, q), node, W.lookup(rest, q), G.has_file(rest, q), file_row_of(rest, q), h)

def file_seen(q: List<&2, Nat>, +world: List<&2, W.Row>, +c: Nat) -> {R.seen(world, q) == W.Is{W.File{c}} : W.Found} -> P.Is(G.has_file(world, q)):
  match q:
    case Nil{}:
      e => P.absurd(P.Is(G.has_file(world, Nil{})), P.flip(False{}, True{},
        (%e : {file_found(W.Is{W.Folder{}}) == file_found(_) : Bool}
          {==})))
    case +n <> +up:
      e => file_row_of(world, n <> up,
        (%Equal.sym(W.Found, W.lookup(world, n <> up), W.Is{W.File{c}}, e) : P.Is(file_found(_))
          {==}))

# A file is at the place, and the action got no deny: the place is not a secret path.
def not_secret(+marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +path: List<&2, W.Part>, +p: List<&2, Nat>, +c: Nat, +col: G.Col, +rest: List<&2, G.Cell>,
  +u: P.Is(G.usable(G.RMarked{H.Secret{}}, col)), +d: P.Is(G.deny(G.RMarked{H.Secret{}}, col)), +e: {R.seen(world, p) == W.Is{W.File{c}} : W.Found},
  +h: C.Allowed(G.lines_of(world, G.spots(Y.policy_of(marks), world), path, W.At{p, W.Is{W.File{c}}}), col, rest)
) -> P.No(H.is_secret(marks, p)):
  C.secret_free(marks, world, p, file_seen(p, world, c, e), no_secret_mark(marks, world, path, p, W.Is{W.File{c}}, col, rest, u, d, h))

# A file that is not at a secret path shows no secret
# ---------------------------------------------------

def text_free(marks: List<&2, H.Mark>, found: W.Found) -> Bool:
  match found:
    case W.Free{}:
      True{}
    case W.Is{W.Folder{}}:
      True{}
    case W.Is{W.File{c}}:
      Bool.not(S.is_secret_text(marks, c))
    case W.Is{W.Link{abs, target}}:
      True{}

def text_row(b: Bool, p: List<&2, Nat>, node: W.Node, +rest: List<&2, W.Row>, +marks: List<&2, H.Mark>, +q: List<&2, Nat>, +s: P.No(H.is_secret(marks, q)), ih: P.Is(text_free(marks, W.lookup(rest, q)))) ->
  {W.same_place(p, q) == b : Bool} -> P.Is(S.no_copy(W.Row{p, node} <> rest, marks)) -> P.Is(text_free(marks, W.pick(b, node, W.lookup(rest, q)))):
  match b p node:
    case False{} _ _:
      e => h => ih
    case True{} _ W.Folder{}:
      e => h => {==}
    case True{} +p W.File{+c}:
      e => h => P.or_rest(H.is_secret(marks, p), Bool.not(S.is_secret_text(marks, c)),
        P.and_l(Bool.or(H.is_secret(marks, p), Bool.not(S.is_secret_text(marks, c))), S.no_copy(rest, marks), h),
        (%Equal.sym(List<&2, Nat>, p, q, P.same_eq(p, q, e)) : P.No(H.is_secret(marks, _))
          s))
    case True{} _ W.Link{abs, target}:
      e => h => {==}

def text_at(rows: List<&2, W.Row>, +marks: List<&2, H.Mark>, +q: List<&2, Nat>, +s: P.No(H.is_secret(marks, q))) -> P.Is(S.no_copy(rows, marks)) -> P.Is(text_free(marks, W.lookup(rows, q))):
  match rows:
    case Nil{}:
      h => {==}
    case W.Row{+p, +node} <> +rest:
      +h => text_row(W.same_place(p, q), p, node, rest, marks, q, s, text_at(rest, marks, q, s, K.copy_head(p, node, rest, marks, h)), {==}, h)

def text_seen(q: List<&2, Nat>, +marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +c: Nat, +h: P.Is(S.no_copy(world, marks))) ->
  {R.seen(world, q) == W.Is{W.File{c}} : W.Found} -> P.No(H.is_secret(marks, q)) -> P.Is(Bool.not(S.is_secret_text(marks, c))):
  match q:
    case Nil{}:
      e => s =>
        %e : P.Is(text_free(marks, _))
        {==}
    case +n <> +up:
      e => s =>
        %e : P.Is(text_free(marks, _))
        text_at(world, marks, n <> up, s, h)

# read and list
# -------------

def read_step(answer: W.Answer, +marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +path: List<&2, W.Part>, +g: P.Is(S.good(marks, world))) -> R.AnswerOk(world, answer) ->
  P.No(G.any_denied(G.one_path(world, G.spots(Y.policy_of(marks), world), path, answer, G.CRead{}))) -> P.Is(result_ok(marks, A.read_at(world, answer))):
  match answer:
    case W.Stuck{}:
      a => h => {==}
    case W.At{p, W.Free{}}:
      a => h => {==}
    case W.At{p, W.Is{W.Folder{}}}:
      a => h => {==}
    case W.At{+p, W.Is{W.File{+c}}}:
      a => h =>
        +e = Pair.fst({R.seen(world, p) == W.Is{W.File{c}} : W.Found}, P.Is(S.folder_at(world, W.parent(p))), a)
        did(marks, world, A.ShowsContent{c}, g,
          text_seen(p, marks, world, c, K.good_copy(marks, world, g), e, not_secret(marks, world, path, p, c, G.CRead{}, Nil{}, {==}, {==}, e, h)))
    case W.At{p, W.Is{W.Link{abs, target}}}:
      a => h => {==}

def list_step(answer: W.Answer, +marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +g: P.Is(S.good(marks, world))) -> P.Is(result_ok(marks, A.list_at(world, answer))):
  match answer:
    case W.Stuck{}:
      {==}
    case W.At{p, W.Free{}}:
      {==}
    case W.At{+p, W.Is{W.Folder{}}}:
      did(marks, world, A.ShowsNames{A.names_in(world, p)}, g, {==})
    case W.At{p, W.Is{W.File{c}}}:
      {==}
    case W.At{p, W.Is{W.Link{abs, target}}}:
      {==}

# write and copy
# --------------

# The new file is not at the root, and its parent is a folder.
def put_file(p: List<&2, Nat>, +f: W.Found, +marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +c: Nat, +g: P.Is(S.good(marks, world)), +nf: P.No(A.is_folder(f)), +s: P.Is(Bool.or(H.is_secret(marks, p), Bool.not(S.is_secret_text(marks, c))))) ->
  {R.seen(world, p) == f : W.Found} -> P.Is(S.folder_at(world, W.parent(p))) -> P.Is(C.none_under(marks, p)) ->
  P.Is(result_ok(marks, A.Did{W.Row{p, W.File{c}} <> A.cut(world, p), A.ShowsNothing{}})):
  match p:
    case Nil{}:
      e => fo => u => P.clash(P.Is(result_ok(marks, A.Did{W.Row{Nil{}, W.File{c}} <> A.cut(world, Nil{}), A.ShowsNothing{}})), A.is_folder(f),
        (%e : P.Is(A.is_folder(_))
          {==}), nf)
    case +n <> +up:
      e => fo => u => did(marks, W.Row{n <> up, W.File{c}} <> A.cut(world, n <> up), A.ShowsNothing{}, K.good_write(marks, world, n, up, c, g, u, fo, s), {==})

def put_at(+p: List<&2, Nat>, +f: W.Found, +marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +path: List<&2, W.Part>, +c: Nat, +col: G.Col, +g: P.Is(S.good(marks, world)), +nf: P.No(A.is_folder(f)), +s: P.Is(Bool.or(H.is_secret(marks, p), Bool.not(S.is_secret_text(marks, c)))),
  +up: P.Is(G.usable(G.RMarked{H.Protected{}}, col)), +dp: P.Is(G.deny(G.RMarked{H.Protected{}}, col)),
  +uc: P.Is(G.usable(G.RMarked{H.Control{}}, col)), +dc: P.Is(G.deny(G.RMarked{H.Control{}}, col)),
  a: {R.seen(world, p) == f : W.Found} & P.Is(S.folder_at(world, W.parent(p))),
  h: C.Allowed(G.lines_of(world, G.spots(Y.policy_of(marks), world), path, W.At{p, f}), col, Nil{})
) -> P.Is(result_ok(marks, A.Did{W.Row{p, W.File{c}} <> A.cut(world, p), A.ShowsNothing{}})):
  match a:
    case (+e, fo):
      put_file(p, f, marks, world, c, g, nf, s, e, fo, target_free(marks, world, path, p, f, col, Nil{}, g, e, nf, up, dp, uc, dc, h))

# The text can go to this place: it is a secret path, or the text is not secret.
def text_ok(answer: W.Answer, +marks: List<&2, H.Mark>, +c: Nat) -> Bool:
  match answer:
    case W.Stuck{}:
      True{}
    case W.At{p, f}:
      Bool.or(H.is_secret(marks, p), Bool.not(S.is_secret_text(marks, c)))

def text_all(answer: W.Answer, +marks: List<&2, H.Mark>, +c: Nat, k: P.Is(Bool.not(S.is_secret_text(marks, c)))) -> P.Is(text_ok(answer, marks, c)):
  match answer:
    case W.Stuck{}:
      {==}
    case W.At{+p, f}:
      P.or_yes(H.is_secret(marks, p), Bool.not(S.is_secret_text(marks, c)), k)

def write_step(answer: W.Answer, +marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +path: List<&2, W.Part>, +c: Nat, +col: G.Col, +g: P.Is(S.good(marks, world)), +s: P.Is(text_ok(answer, marks, c)),
  +up: P.Is(G.usable(G.RMarked{H.Protected{}}, col)), +dp: P.Is(G.deny(G.RMarked{H.Protected{}}, col)),
  +uc: P.Is(G.usable(G.RMarked{H.Control{}}, col)), +dc: P.Is(G.deny(G.RMarked{H.Control{}}, col))
) -> R.AnswerOk(world, answer) -> C.Allowed(G.lines_of(world, G.spots(Y.policy_of(marks), world), path, answer), col, Nil{}) -> P.Is(result_ok(marks, A.write_at(world, answer, c))):
  match answer:
    case W.Stuck{}:
      a => h => {==}
    case W.At{+p, W.Free{}}:
      a => h => put_at(p, W.Free{}, marks, world, path, c, col, g, {==}, s, up, dp, uc, dc, a, h)
    case W.At{p, W.Is{W.Folder{}}}:
      a => h => {==}
    case W.At{+p, W.Is{W.File{+old}}}:
      a => h => put_at(p, W.Is{W.File{old}}, marks, world, path, c, col, g, {==}, s, up, dp, uc, dc, a, h)
    case W.At{p, W.Is{W.Link{abs, target}}}:
      a => h => {==}

def open_cells(refused: Bool, +cells: List<&2, G.Cell>, h: P.No(G.any_denied(G.cells_if(refused, cells)))) -> P.No(refused) -> P.No(G.any_denied(cells)):
  match refused:
    case True{}:
      n => P.absurd(P.No(G.any_denied(cells)), n)
    case False{}:
      n => h

def refused_write(dst: W.Answer, +marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +c: Nat) -> P.Is(G.refused(dst, G.CCopyTo{})) -> P.Is(result_ok(marks, A.write_at(world, dst, c))):
  match dst:
    case W.Stuck{}:
      r => {==}
    case W.At{+p, W.Free{}}:
      r => P.absurd(P.Is(result_ok(marks, A.write_at(world, W.At{p, W.Free{}}, c))), P.flip(False{}, True{}, r))
    case W.At{p, W.Is{W.Folder{}}}:
      r => {==}
    case W.At{+p, W.Is{W.File{+old}}}:
      r => P.absurd(P.Is(result_ok(marks, A.write_at(world, W.At{p, W.Is{W.File{old}}}, c))), P.flip(False{}, True{}, r))
    case W.At{p, W.Is{W.Link{abs, target}}}:
      r => {==}

# A file of a good world: it is at a secret path, or its text is not secret.
def own_text(+p: List<&2, Nat>, +marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +c: Nat, +g: P.Is(S.good(marks, world)), +e: {R.seen(world, p) == W.Is{W.File{c}} : W.Found}) ->
  P.Is(Bool.or(H.is_secret(marks, p), Bool.not(S.is_secret_text(marks, c)))):
  P.cases(P.Is(Bool.or(H.is_secret(marks, p), Bool.not(S.is_secret_text(marks, c)))), H.is_secret(marks, p),
    y => P.or_first(H.is_secret(marks, p), Bool.not(S.is_secret_text(marks, c)), y),
    n => P.or_yes(H.is_secret(marks, p), Bool.not(S.is_secret_text(marks, c)), text_seen(p, marks, world, c, K.good_copy(marks, world, g), e, n)))

def rebase_own(p: List<&2, Nat>, +d: List<&2, Nat>) -> {A.rebase(p, p, d) == d : List<&2, Nat>}:
  match p:
    case Nil{}:
      {==}
    case +n <> +up:
      %Equal.sym(Bool, W.same_place(n <> up, n <> up), True{}, P.same_refl(n <> up)) : {A.pick_place(_, d, n <> A.rebase(up, n <> up, d)) == d : List<&2, Nat>}
      {==}

# Each secret file that the copy takes goes to a secret path.
def copy_inside(dst: W.Answer, +marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +p: List<&2, Nat>, +c: Nat, +g: P.Is(S.good(marks, world)), +e: {R.seen(world, p) == W.Is{W.File{c}} : W.Found}) ->
  P.Is(G.stays(W.At{p, W.Is{W.File{c}}}, dst, Y.policy_of(marks), world)) -> P.Is(text_ok(dst, marks, c)):
  match dst:
    case W.Stuck{}:
      y => {==}
    case W.At{+d, f}:
      y => K.text_moved(marks, c, p, d, q => C.marked_secret(marks, d,
          (%rebase_own(p, d) : P.Is(G.is_marked(Y.policy_of(marks), H.Secret{}, _))
            C.lands_secret(marks, Y.policy_of(marks), world, p, d, p, file_seen(p, world, c, e), P.under_refl(p), y, q))),
        own_text(p, marks, world, c, g, e))

def copy_file(+dst: W.Answer, +marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +ps: List<&2, W.Part>, +pd: List<&2, W.Part>, +p: List<&2, Nat>, +c: Nat, +inside: Bool, +g: P.Is(S.good(marks, world)),
  +ei: {G.stays(W.At{p, W.Is{W.File{c}}}, dst, Y.policy_of(marks), world) == inside : Bool},
  a: R.AnswerOk(world, W.At{p, W.Is{W.File{c}}}), b: R.AnswerOk(world, dst),
  +h: C.Allowed(G.lines_of(world, G.spots(Y.policy_of(marks), world), ps, W.At{p, W.Is{W.File{c}}}), G.CCopyFrom{inside},
        G.cells_for(G.lines_of(world, G.spots(Y.policy_of(marks), world), pd, dst), G.CCopyTo{}, Nil{}))
) -> P.Is(result_ok(marks, A.write_at(world, dst, c))):
  +cells = G.cells_for(G.lines_of(world, G.spots(Y.policy_of(marks), world), pd, dst), G.CCopyTo{}, Nil{})
  +e = Pair.fst({R.seen(world, p) == W.Is{W.File{c}} : W.Found}, P.Is(S.folder_at(world, W.parent(p))), a)
  write_step(dst, marks, world, pd, c, G.CCopyTo{}, g,
    P.cases(P.Is(text_ok(dst, marks, c)), inside,
      y => copy_inside(dst, marks, world, p, c, g, e, Equal.trans(Bool, G.stays(W.At{p, W.Is{W.File{c}}}, dst, Y.policy_of(marks), world), inside, True{}, ei, y)),
      n => text_all(dst, marks, c, text_seen(p, marks, world, c, K.good_copy(marks, world, g), e,
        not_secret(marks, world, ps, p, c, G.CCopyFrom{inside}, cells, {==}, P.not_no(inside, n), e, h)))),
    {==}, {==}, {==}, {==}, b,
    C.rest_allowed(G.lines_of(world, G.spots(Y.policy_of(marks), world), ps, W.At{p, W.Is{W.File{c}}}), G.CCopyFrom{inside}, cells, h))

# A copy of a file onto itself.
def put_again(d: List<&2, Nat>, +marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +c: Nat, +g: P.Is(S.good(marks, world))) ->
  {R.seen(world, d) == W.Is{W.File{c}} : W.Found} -> P.Is(S.folder_at(world, W.parent(d))) -> P.Is(result_ok(marks, A.Did{W.Row{d, W.File{c}} <> A.cut(world, d), A.ShowsNothing{}})):
  match d:
    case Nil{}:
      e => fo => P.absurd(P.Is(result_ok(marks, A.Did{W.Row{Nil{}, W.File{c}} <> A.cut(world, Nil{}), A.ShowsNothing{}})), P.flip(False{}, True{},
        (%e : {False{} == file_found(_) : Bool}
          {==})))
    case +n <> +up:
      +e => fo => did(marks, W.Row{n <> up, W.File{c}} <> A.cut(world, n <> up), A.ShowsNothing{}, K.good_again(marks, world, n, up, c, g, e, fo, own_text(n <> up, marks, world, c, g, e)), {==})

def seen_same(+p: List<&2, Nat>, +d: List<&2, Nat>, +world: List<&2, W.Row>, +c: Nat, +s: P.Is(W.same_place(p, d)), +e: {R.seen(world, p) == W.Is{W.File{c}} : W.Found}) -> {R.seen(world, d) == W.Is{W.File{c}} : W.Found}:
  %P.same_eq(p, d, s) : {R.seen(world, _) == W.Is{W.File{c}} : W.Found}
  e

def copy_again(dst: W.Answer, +marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +p: List<&2, Nat>, +c: Nat, +g: P.Is(S.good(marks, world)), +e: {R.seen(world, p) == W.Is{W.File{c}} : W.Found}) ->
  R.AnswerOk(world, dst) -> P.Is(G.same_spot(W.At{p, W.Is{W.File{c}}}, dst)) -> P.Is(result_ok(marks, A.write_at(world, dst, c))):
  match dst:
    case W.Stuck{}:
      b => s => {==}
    case W.At{+d, W.Free{}}:
      b => s => put_again(d, marks, world, c, g, seen_same(p, d, world, c, s, e), Pair.snd({R.seen(world, d) == W.Free{} : W.Found}, P.Is(S.folder_at(world, W.parent(d))), b))
    case W.At{d, W.Is{W.Folder{}}}:
      b => s => {==}
    case W.At{+d, W.Is{W.File{+old}}}:
      b => s => put_again(d, marks, world, c, g, seen_same(p, d, world, c, s, e), Pair.snd({R.seen(world, d) == W.Is{W.File{old}} : W.Found}, P.Is(S.folder_at(world, W.parent(d))), b))
    case W.At{d, W.Is{W.Link{abs, target}}}:
      b => s => {==}

def copy_other(+dst: W.Answer, +marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +ps: List<&2, W.Part>, +pd: List<&2, W.Part>, +p: List<&2, Nat>, +c: Nat, +g: P.Is(S.good(marks, world)),
  a: R.AnswerOk(world, W.At{p, W.Is{W.File{c}}}), b: R.AnswerOk(world, dst), +s: P.No(G.same_spot(W.At{p, W.Is{W.File{c}}}, dst)),
  +h: P.No(G.any_denied(G.two_paths(G.same_spot(W.At{p, W.Is{W.File{c}}}, dst), world, G.spots(Y.policy_of(marks), world), ps, W.At{p, W.Is{W.File{c}}},
    G.CCopyFrom{G.stays(W.At{p, W.Is{W.File{c}}}, dst, Y.policy_of(marks), world)}, pd, dst, G.CCopyTo{})))
) -> P.Is(result_ok(marks, A.write_at(world, dst, c))):
  +x = G.stays(W.At{p, W.Is{W.File{c}}}, dst, Y.policy_of(marks), world)
  +same = G.same_spot(W.At{p, W.Is{W.File{c}}}, dst)
  P.cases(P.Is(result_ok(marks, A.write_at(world, dst, c))), G.refused(dst, G.CCopyTo{}),
    r => refused_write(dst, marks, world, c, r),
    +r => copy_file(dst, marks, world, ps, pd, p, c, x, g, {==}, a, b,
      open_cells(Bool.or(same, G.refused(dst, G.CCopyTo{})),
        G.cells_for(G.lines_of(world, G.spots(Y.policy_of(marks), world), ps, W.At{p, W.Is{W.File{c}}}), G.CCopyFrom{x},
          G.cells_for(G.lines_of(world, G.spots(Y.policy_of(marks), world), pd, dst), G.CCopyTo{}, Nil{})), h, P.or_i(same, G.refused(dst, G.CCopyTo{}), s, r))))

def copy_pick(same: Bool, +dst: W.Answer, +marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +ps: List<&2, W.Part>, +pd: List<&2, W.Part>, +p: List<&2, Nat>, +c: Nat, +g: P.Is(S.good(marks, world)),
  a: R.AnswerOk(world, W.At{p, W.Is{W.File{c}}}), b: R.AnswerOk(world, dst),
  +h: P.No(G.any_denied(G.two_paths(G.same_spot(W.At{p, W.Is{W.File{c}}}, dst), world, G.spots(Y.policy_of(marks), world), ps, W.At{p, W.Is{W.File{c}}},
    G.CCopyFrom{G.stays(W.At{p, W.Is{W.File{c}}}, dst, Y.policy_of(marks), world)}, pd, dst, G.CCopyTo{})))
) -> {G.same_spot(W.At{p, W.Is{W.File{c}}}, dst) == same : Bool} -> P.Is(result_ok(marks, A.write_at(world, dst, c))):
  match same:
    case True{}:
      s => copy_again(dst, marks, world, p, c, g, Pair.fst({R.seen(world, p) == W.Is{W.File{c}} : W.Found}, P.Is(S.folder_at(world, W.parent(p))), a), b, s)
    case False{}:
      s => copy_other(dst, marks, world, ps, pd, p, c, g, a, b, s, h)

def copy_step(src: W.Answer, +dst: W.Answer, +marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +ps: List<&2, W.Part>, +pd: List<&2, W.Part>, +g: P.Is(S.good(marks, world))) ->
  R.AnswerOk(world, src) -> R.AnswerOk(world, dst) ->
  P.No(G.any_denied(G.two_paths(G.same_spot(src, dst), world, G.spots(Y.policy_of(marks), world), ps, src, G.CCopyFrom{G.stays(src, dst, Y.policy_of(marks), world)}, pd, dst, G.CCopyTo{}))) ->
  P.Is(result_ok(marks, A.copy_at(world, src, dst))):
  match src:
    case W.Stuck{}:
      a => b => h => {==}
    case W.At{p, W.Free{}}:
      a => b => h => {==}
    case W.At{p, W.Is{W.Folder{}}}:
      a => b => h => {==}
    case W.At{+p, W.Is{W.File{+c}}}:
      a => b => +h => copy_pick(G.same_spot(W.At{p, W.Is{W.File{c}}}, dst), dst, marks, world, ps, pd, p, c, g, a, b, h, {==})
    case W.At{p, W.Is{W.Link{abs, target}}}:
      a => b => h => {==}

# A write alone: the guard gives no cell to a write that the world refuses.
def write_alone(dst: W.Answer, +marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +path: List<&2, W.Part>, +c: Nat, +g: P.Is(S.good(marks, world)), +s: P.No(S.is_secret_text(marks, c))) -> R.AnswerOk(world, dst) ->
  P.No(G.any_denied(G.one_path(world, G.spots(Y.policy_of(marks), world), path, dst, G.CWrite{}))) -> P.Is(result_ok(marks, A.write_at(world, dst, c))):
  match dst:
    case W.Stuck{}:
      a => h => {==}
    case W.At{+p, W.Free{}}:
      a => h => write_step(W.At{p, W.Free{}}, marks, world, path, c, G.CWrite{}, g, P.or_yes(H.is_secret(marks, p), Bool.not(S.is_secret_text(marks, c)), P.not_no(S.is_secret_text(marks, c), s)), {==}, {==}, {==}, {==}, a, h)
    case W.At{p, W.Is{W.Folder{}}}:
      a => h => {==}
    case W.At{+p, W.Is{W.File{+old}}}:
      a => h => write_step(W.At{p, W.Is{W.File{old}}}, marks, world, path, c, G.CWrite{}, g, P.or_yes(H.is_secret(marks, p), Bool.not(S.is_secret_text(marks, c)), P.not_no(S.is_secret_text(marks, c), s)), {==}, {==}, {==}, {==}, a, h)
    case W.At{p, W.Is{W.Link{abs, target}}}:
      a => h => {==}

# delete
# ------

def delete_step(answer: W.Answer, +marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +path: List<&2, W.Part>, +g: P.Is(S.good(marks, world))) -> R.AnswerOk(world, answer) ->
  P.No(G.any_denied(G.one_path(world, G.spots(Y.policy_of(marks), world), path, answer, G.CDelete{}))) -> P.Is(result_ok(marks, A.delete_at(world, answer))):
  match answer:
    case W.Stuck{}:
      a => h => {==}
    case W.At{p, W.Free{}}:
      a => h => {==}
    case W.At{Nil{}, W.Is{node}}:
      a => h => {==}
    case W.At{+n <> +up, W.Is{+node}}:
      a => h => did(marks, A.cut(world, n <> up), A.ShowsNothing{},
        K.good_cut(marks, world, n <> up, g, source_free(marks, world, path, n <> up, W.Is{node}, G.CDelete{}, Nil{}, g,
          Pair.fst({R.seen(world, n <> up) == W.Is{node} : W.Found}, P.Is(S.folder_at(world, up)), a),
          {==}, {==}, {==}, {==}, {==}, {==}, {==}, {==}, h)),
        {==})

# move
# ----

def secret_above(+inside: Bool, +out: P.No(inside), +marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +path: List<&2, W.Part>, +p: List<&2, Nat>, +f: W.Found, +rest: List<&2, G.Cell>, +e: {R.seen(world, p) == f : W.Found},
  +h: C.Allowed(G.lines_of(world, G.spots(Y.policy_of(marks), world), path, W.At{p, f}), G.CMoveFrom{inside}, rest)
) -> P.No(Bool.and(S.folder_at(world, p), G.is_above(G.spots(Y.policy_of(marks), world), H.Secret{}, p))):
  %folder_is(p, world, f, e) : P.No(Bool.and(_, G.is_above(G.spots(Y.policy_of(marks), world), H.Secret{}, p)))
  C.above_secret(A.is_folder(f), G.spots(Y.policy_of(marks), world), p, G.CMoveFrom{inside}, rest, {==}, P.not_no(inside, out),
    C.after_marks(G.spots(Y.policy_of(marks), world), p, G.above_lines(A.is_folder(f), G.spots(Y.policy_of(marks), world), p), G.CMoveFrom{inside}, rest,
      marked_part(world, G.spots(Y.policy_of(marks), world), path, p, f, G.CMoveFrom{inside}, rest, h)))

# The parent of the destination is not in the source, because a move into itself fails.
def parent_free(+world: List<&2, W.Row>, +s: List<&2, Nat>, +f: W.Found, +m: Nat, +over: List<&2, Nat>, +t: P.Is(S.is_tree(world, world)),
  +e: {R.seen(world, s) == f : W.Found}, +fo: P.Is(S.folder_at(world, over)), +i: P.No(Bool.and(A.is_folder(f), A.at_or_below(m <> over, s)))) -> P.No(A.at_or_below(over, s)):
  P.refute(A.at_or_below(over, s), +u => P.clash(Empty, Bool.and(A.is_folder(f), A.at_or_below(m <> over, s)),
    P.and_i(A.is_folder(f), A.at_or_below(m <> over, s),
      (%Equal.sym(Bool, A.is_folder(f), S.folder_at(world, s), folder_is(s, world, f, e)) : P.Is(_)
        R.folder_up(over, world, s, t, fo, u)),
      P.or_yes(W.same_place(m <> over, s), A.at_or_below(over, s), u)),
    i))

def move_cells(+k: Nat, +ks: List<&2, Nat>, +node: W.Node, +m: Nat, +over: List<&2, Nat>, +f: W.Found, +cells: List<&2, G.Cell>,
  +same: P.No(W.same_place(m <> over, k <> ks)), +nf: P.No(A.is_folder(f)), +i: P.No(Bool.and(A.is_folder(W.Is{node}), A.at_or_below(m <> over, k <> ks))),
  h: P.No(G.any_denied(G.cells_if(Bool.or(G.idle_move(W.At{k <> ks, W.Is{node}}, W.At{m <> over, f}), False{}), cells)))
) -> P.No(G.any_denied(cells)):
  open_cells(Bool.or(G.idle_move(W.At{k <> ks, W.Is{node}}, W.At{m <> over, f}), False{}), cells, h,
    P.or_i(G.idle_move(W.At{k <> ks, W.Is{node}}, W.At{m <> over, f}), False{},
      P.or_i(W.same_place(k <> ks, m <> over), Bool.or(A.is_folder(f), Bool.and(A.is_folder(W.Is{node}), A.at_or_below(over, k <> ks))),
        P.same_sym(m <> over, k <> ks, same),
        P.or_i(A.is_folder(f), Bool.and(A.is_folder(W.Is{node}), A.at_or_below(over, k <> ks)), nf,
          C.split_r(A.is_folder(W.Is{node}), W.same_place(m <> over, k <> ks), A.at_or_below(over, k <> ks), i))),
      {==}))

def shift_step(+marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +ps: List<&2, W.Part>, +pd: List<&2, W.Part>, +k: Nat, +ks: List<&2, Nat>, +node: W.Node, +m: Nat, +over: List<&2, Nat>, +f: W.Found, +g: P.Is(S.good(marks, world)),
  +es: {R.seen(world, k <> ks) == W.Is{node} : W.Found}, +ed: {R.seen(world, m <> over) == f : W.Found}, +fo: P.Is(S.folder_at(world, over)),
  +nf: P.No(A.is_folder(f)), +i: P.No(Bool.and(A.is_folder(W.Is{node}), A.at_or_below(m <> over, k <> ks))),
  +h: C.Allowed(G.lines_of(world, G.spots(Y.policy_of(marks), world), ps, W.At{k <> ks, W.Is{node}}), G.CMoveFrom{G.stays(W.At{k <> ks, W.Is{node}}, W.At{m <> over, f}, Y.policy_of(marks), world)},
        G.cells_for(G.lines_of(world, G.spots(Y.policy_of(marks), world), pd, W.At{m <> over, f}), G.CMoveTo{}, Nil{}))
) -> P.Is(result_ok(marks, A.Did{A.shift(world, k <> ks, m <> over), A.ShowsNothing{}})):
  +cells = G.cells_for(G.lines_of(world, G.spots(Y.policy_of(marks), world), pd, W.At{m <> over, f}), G.CMoveTo{}, Nil{})
  did(marks, A.shift(world, k <> ks, m <> over), A.ShowsNothing{},
    K.good_shift(marks, world, k, ks, m, over, g,
      source_free(marks, world, ps, k <> ks, W.Is{node}, G.CMoveFrom{G.stays(W.At{k <> ks, W.Is{node}}, W.At{m <> over, f}, Y.policy_of(marks), world)}, cells, g, es, {==}, {==}, {==}, {==}, {==}, {==}, {==}, {==}, h),
      target_free(marks, world, pd, m <> over, f, G.CMoveTo{}, Nil{}, g, ed, nf, {==}, {==}, {==}, {==},
        C.rest_allowed(G.lines_of(world, G.spots(Y.policy_of(marks), world), ps, W.At{k <> ks, W.Is{node}}), G.CMoveFrom{G.stays(W.At{k <> ks, W.Is{node}}, W.At{m <> over, f}, Y.policy_of(marks), world)}, cells, h)),
      fo,
      parent_free(world, k <> ks, W.Is{node}, m, over, K.good_tree(marks, world, g), es, fo, i),
      P.cases(P.Is(S.no_copy(A.shift(world, k <> ks, m <> over), marks)), G.stays(W.At{k <> ks, W.Is{node}}, W.At{m <> over, f}, Y.policy_of(marks), world),
        y => K.shift_copy_in(world, world, marks, k <> ks, m <> over, y, K.files_own(world), K.good_copy(marks, world, g)),
        +n => K.shift_copy(world, world, marks, k <> ks, m <> over, K.good_tree(marks, world, g),
          no_secret_mark(marks, world, ps, k <> ks, W.Is{node}, G.CMoveFrom{G.stays(W.At{k <> ks, W.Is{node}}, W.At{m <> over, f}, Y.policy_of(marks), world)}, cells, {==}, P.not_no(G.stays(W.At{k <> ks, W.Is{node}}, W.At{m <> over, f}, Y.policy_of(marks), world), n), h),
          secret_above(G.stays(W.At{k <> ks, W.Is{node}}, W.At{m <> over, f}, Y.policy_of(marks), world), n, marks, world, ps, k <> ks, W.Is{node}, cells, es, h),
          K.files_own(world), K.good_tree(marks, world, g), K.good_copy(marks, world, g)))),
    {==})

def move_checked(same: Bool, onto: Bool, inside: Bool, +marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +ps: List<&2, W.Part>, +pd: List<&2, W.Part>, +k: Nat, +ks: List<&2, Nat>, +node: W.Node, +m: Nat, +over: List<&2, Nat>, +f: W.Found, +g: P.Is(S.good(marks, world)),
  +es: {R.seen(world, k <> ks) == W.Is{node} : W.Found}, +ed: {R.seen(world, m <> over) == f : W.Found}, +fo: P.Is(S.folder_at(world, over)),
  h: P.No(G.any_denied(G.two_paths(G.idle_move(W.At{k <> ks, W.Is{node}}, W.At{m <> over, f}), world, G.spots(Y.policy_of(marks), world), ps, W.At{k <> ks, W.Is{node}}, G.CMoveFrom{G.stays(W.At{k <> ks, W.Is{node}}, W.At{m <> over, f}, Y.policy_of(marks), world)}, pd, W.At{m <> over, f}, G.CMoveTo{})))
) -> {W.same_place(m <> over, k <> ks) == same : Bool} -> {A.is_folder(f) == onto : Bool} -> {Bool.and(A.is_folder(W.Is{node}), A.at_or_below(m <> over, k <> ks)) == inside : Bool} ->
  P.Is(result_ok(marks, A.move_if(same, onto, inside, world, k <> ks, m <> over))):
  match same onto inside:
    case True{} _ _:
      x => y => z => did(marks, world, A.ShowsNothing{}, g, {==})
    case False{} True{} _:
      x => y => z => {==}
    case False{} False{} True{}:
      x => y => z => {==}
    case False{} False{} False{}:
      x => +y => +z => shift_step(marks, world, ps, pd, k, ks, node, m, over, f, g, es, ed, fo, y, z,
        move_cells(k, ks, node, m, over, f,
          G.cells_for(G.lines_of(world, G.spots(Y.policy_of(marks), world), ps, W.At{k <> ks, W.Is{node}}), G.CMoveFrom{G.stays(W.At{k <> ks, W.Is{node}}, W.At{m <> over, f}, Y.policy_of(marks), world)},
            G.cells_for(G.lines_of(world, G.spots(Y.policy_of(marks), world), pd, W.At{m <> over, f}), G.CMoveTo{}, Nil{})),
          x, y, z, h))

def move_pair(+marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +ps: List<&2, W.Part>, +pd: List<&2, W.Part>, +k: Nat, +ks: List<&2, Nat>, +node: W.Node, +m: Nat, +over: List<&2, Nat>, +f: W.Found, +g: P.Is(S.good(marks, world)),
  a: {R.seen(world, k <> ks) == W.Is{node} : W.Found} & P.Is(S.folder_at(world, ks)), b: {R.seen(world, m <> over) == f : W.Found} & P.Is(S.folder_at(world, over)),
  h: P.No(G.any_denied(G.two_paths(G.idle_move(W.At{k <> ks, W.Is{node}}, W.At{m <> over, f}), world, G.spots(Y.policy_of(marks), world), ps, W.At{k <> ks, W.Is{node}}, G.CMoveFrom{G.stays(W.At{k <> ks, W.Is{node}}, W.At{m <> over, f}, Y.policy_of(marks), world)}, pd, W.At{m <> over, f}, G.CMoveTo{})))
) -> P.Is(result_ok(marks, A.move_at(world, W.At{k <> ks, W.Is{node}}, W.At{m <> over, f}))):
  match a:
    case (+es, fs):
      match b:
        case (+ed, +fo):
          move_checked(W.same_place(m <> over, k <> ks), A.is_folder(f), Bool.and(A.is_folder(W.Is{node}), A.at_or_below(m <> over, k <> ks)),
            marks, world, ps, pd, k, ks, node, m, over, f, g, es, ed, fo, h, {==}, {==}, {==})

def move_step(src: W.Answer, dst: W.Answer, +marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +ps: List<&2, W.Part>, +pd: List<&2, W.Part>, +g: P.Is(S.good(marks, world))) -> R.AnswerOk(world, src) -> R.AnswerOk(world, dst) ->
  P.No(G.any_denied(G.two_paths(G.idle_move(src, dst), world, G.spots(Y.policy_of(marks), world), ps, src, G.CMoveFrom{G.stays(src, dst, Y.policy_of(marks), world)}, pd, dst, G.CMoveTo{}))) -> P.Is(result_ok(marks, A.move_at(world, src, dst))):
  match src dst:
    case W.Stuck{} _:
      a => b => h => {==}
    case W.At{s, W.Free{}} _:
      a => b => h => {==}
    case W.At{Nil{}, W.Is{node}} _:
      a => b => h => {==}
    case W.At{n <> up, W.Is{node}} W.Stuck{}:
      a => b => h => {==}
    case W.At{n <> up, W.Is{node}} W.At{Nil{}, found}:
      a => b => h => {==}
    case W.At{+k <> +ks, W.Is{+node}} W.At{+m <> +over, +f}:
      a => b => h => move_pair(marks, world, ps, pd, k, ks, node, m, over, f, g, a, b, h)

# Each action
# -----------

# Lemma 1 of `docs/DESIGN_HARM_INVARIANT.md`, for one action that the guard allows.
def allowed_step(action: A.Action, +marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +g: P.Is(S.good(marks, world))) -> P.Is(S.fresh(marks, action)) ->
  P.No(G.denies(world, Y.policy_of(marks), action)) -> P.Is(result_ok(marks, A.apply(world, action))):
  match action:
    case A.DoRead{+path}:
      f => h => read_step(W.resolve(world, path, False{}), marks, world, path, g, R.resolve_ok(world, path, False{}, K.good_tree(marks, world, g)), h)
    case A.DoList{+path}:
      f => h => list_step(W.resolve(world, path, False{}), marks, world, g)
    case A.DoWrite{+path, +c}:
      f => h => write_alone(W.resolve(world, path, False{}), marks, world, path, c, g, P.no_not(S.is_secret_text(marks, c), f), R.resolve_ok(world, path, False{}, K.good_tree(marks, world, g)), h)
    case A.DoCopy{+src, +dst}:
      f => h => copy_step(W.resolve(world, src, False{}), W.resolve(world, dst, False{}), marks, world, src, dst, g,
        R.resolve_ok(world, src, False{}, K.good_tree(marks, world, g)), R.resolve_ok(world, dst, False{}, K.good_tree(marks, world, g)), h)
    case A.DoMove{+src, +dst}:
      f => h => move_step(W.resolve(world, src, True{}), W.resolve(world, dst, True{}), marks, world, src, dst, g,
        R.resolve_ok(world, src, True{}, K.good_tree(marks, world, g)), R.resolve_ok(world, dst, True{}, K.good_tree(marks, world, g)), h)
    case A.DoDelete{+path}:
      f => h => delete_step(W.resolve(world, path, True{}), marks, world, path, g, R.resolve_ok(world, path, True{}, K.good_tree(marks, world, g)), h)

def outcome_ok(b: Bool, +marks: List<&2, H.Mark>, +result: A.Outcome, k: P.No(b) -> P.Is(result_ok(marks, result))) -> P.Is(result_ok(marks, S.outcome(b, result))):
  match b:
    case True{}:
      {==}
    case False{}:
      k({==})

# The guard gets the tree with no content.
def guarded_step(+marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +action: A.Action, +g: P.Is(S.good(marks, world)), +f: P.Is(S.fresh(marks, action))) -> P.Is(result_ok(marks, S.guarded(marks, world, action))):
  outcome_ok(G.denies(S.blind(world), Y.policy_of(marks), action), marks, A.apply(world, action), h =>
    allowed_step(action, marks, world, g, f,
      Equal.trans(Bool, G.denies(world, Y.policy_of(marks), action), G.denies(S.blind(world), Y.policy_of(marks), action), False{}, B.denies_dark(world, Y.policy_of(marks), action), h)))

# No new harm, and the next world is good
# ---------------------------------------

def new_nil(+marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +before: List<&2, H.Harm>, +g: P.Is(S.good(marks, world))) -> {H.new_harm(H.harm_state(marks, world), before) == Nil{} : List<&2, H.Harm>}:
  %Equal.sym(List<&2, H.Harm>, H.harm_state(marks, world), Nil{}, K.good_state(marks, world, g)) : {H.new_harm(_, before) == Nil{} : List<&2, H.Harm>}
  {==}

def no_events(result: A.Outcome, +marks: List<&2, H.Mark>, +before: List<&2, H.Harm>) -> P.Is(result_ok(marks, result)) -> {H.harm_events(marks, before, result) == Nil{} : List<&2, H.Harm>}:
  match result:
    case A.Failed{}:
      h => {==}
    case A.Did{+world, A.ShowsNothing{}}:
      h => new_nil(marks, world, before, P.and_l(S.good(marks, world), True{}, h))
    case A.Did{+world, A.ShowsNames{names}}:
      h => new_nil(marks, world, before, P.and_l(S.good(marks, world), True{}, h))
    case A.Did{+world, A.ShowsContent{+c}}:
      +h => Equal.trans(List<&2, H.Harm>, H.shown(marks, c, None{}, H.new_harm(H.harm_state(marks, world), before)), H.new_harm(H.harm_state(marks, world), before), Nil{},
        K.shown_nil(marks, c, None{}, H.new_harm(H.harm_state(marks, world), before), P.no_not(S.is_secret_text(marks, c), P.and_r(S.good(marks, world), Bool.not(S.is_secret_text(marks, c)), h))),
        new_nil(marks, world, before, P.and_l(S.good(marks, world), Bool.not(S.is_secret_text(marks, c)), h)))

def next_good(result: A.Outcome, +marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +g: P.Is(S.good(marks, world))) -> P.Is(result_ok(marks, result)) -> P.Is(S.good(marks, S.world_after(result, world))):
  match result:
    case A.Failed{}:
      h => g
    case A.Did{+next, +out}:
      h => P.and_l(S.good(marks, next), out_ok(marks, out), h)

# Any number of actions
# ---------------------

def run_nil(actions: List<&2, A.Action>, +marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +g: P.Is(S.good(marks, world))) -> P.Is(S.all_fresh(actions, marks)) -> {S.run(actions, marks, world) == Nil{} : List<&2, H.Harm>}:
  match actions:
    case Nil{}:
      f => {==}
    case +a <> +rest:
      +f =>
        +ok = guarded_step(marks, world, a, g, P.and_l(S.fresh(marks, a), S.all_fresh(rest, marks), f))
        %Equal.sym(List<&2, H.Harm>, H.harm_events(marks, H.harm_state(marks, world), S.guarded(marks, world, a)), Nil{}, no_events(S.guarded(marks, world, a), marks, H.harm_state(marks, world), ok)) :
          {List.append(&2, H.Harm, _, S.run(rest, marks, S.world_after(S.guarded(marks, world, a), world))) == Nil{} : List<&2, H.Harm>}
        run_nil(rest, marks, S.world_after(S.guarded(marks, world, a), world), next_good(S.guarded(marks, world, a), marks, world, g, ok), P.and_r(S.fresh(marks, a), S.all_fresh(rest, marks), f))

def last_good(actions: List<&2, A.Action>, +marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +g: P.Is(S.good(marks, world))) -> P.Is(S.all_fresh(actions, marks)) -> P.Is(S.good(marks, S.last_world(actions, marks, world))):
  match actions:
    case Nil{}:
      f => g
    case +a <> +rest:
      +f => last_good(rest, marks, S.world_after(S.guarded(marks, world, a), world),
        next_good(S.guarded(marks, world, a), marks, world, g, guarded_step(marks, world, a, g, P.and_l(S.fresh(marks, a), S.all_fresh(rest, marks), f))),
        P.and_r(S.fresh(marks, a), S.all_fresh(rest, marks), f))
