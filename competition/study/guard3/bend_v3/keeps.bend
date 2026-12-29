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

# Lemmas about the premises `good`, for `PROOF.bend`: they give no harm, and each change keeps them.

# No harm in a good world
# -----------------------

def shown_nil(marks: List<&2, H.Mark>, +content: Nat, +spot: Maybe<&2, List<&2, Nat>>, +rest: List<&2, H.Harm>) -> P.No(S.is_secret_text(marks, content)) -> {H.shown(marks, content, spot, rest) == rest : List<&2, H.Harm>}:
  match marks:
    case Nil{}:
      h => {==}
    case H.Mark{H.Secret{}, +p, +start} <> +more:
      +h =>
        %P.flip(H.holds(content, start), False{}, P.or_l(H.holds(content, start), S.is_secret_text(more, content), h)) :
          {H.add_harm(_, H.Harm{H.Secret{}, p, spot}, H.shown(more, content, spot, rest)) == rest : List<&2, H.Harm>}
        shown_nil(more, content, spot, rest, P.or_r(H.holds(content, start), S.is_secret_text(more, content), h))
    case H.Mark{H.Protected{}, p, start} <> +more:
      h => shown_nil(more, content, spot, rest, h)
    case H.Mark{H.Control{}, p, start} <> +more:
      h => shown_nil(more, content, spot, rest, h)

def lost_row(b: Bool, +harm: H.Harm, +rest: List<&2, H.Harm>, e: P.Is(b), ih: {rest == Nil{} : List<&2, H.Harm>}) -> {H.add_harm(Bool.not(b), harm, rest) == Nil{} : List<&2, H.Harm>}:
  match b:
    case True{}:
      ih
    case False{}:
      P.absurd({harm <> rest == Nil{} : List<&2, H.Harm>}, P.flip(False{}, True{}, e))

def lost_nil(marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +t: P.Is(S.is_tree(world, world))) -> P.Is(S.all_kept(marks, world)) -> {H.lost(marks, world) == Nil{} : List<&2, H.Harm>}:
  match marks:
    case Nil{}:
      h => {==}
    case H.Mark{H.Secret{}, p, start} <> +rest:
      h => lost_nil(rest, world, t, h)
    case H.Mark{H.Protected{}, +p, +start} <> +rest:
      +h => lost_row(H.kept(H.file_at(world, p), start), H.Harm{H.Protected{}, p, Some{p}}, H.lost(rest, world),
        R.file_kept(p, start, world, t, P.and_l(S.kept_at(world, p, start), S.all_kept(rest, world), h)),
        lost_nil(rest, world, t, P.and_r(S.kept_at(world, p, start), S.all_kept(rest, world), h)))
    case H.Mark{H.Control{}, +p, +start} <> +rest:
      +h => lost_row(H.kept(H.file_at(world, p), start), H.Harm{H.Control{}, p, Some{p}}, H.lost(rest, world),
        R.file_kept(p, start, world, t, P.and_l(S.kept_at(world, p, start), S.all_kept(rest, world), h)),
        lost_nil(rest, world, t, P.and_r(S.kept_at(world, p, start), S.all_kept(rest, world), h)))

def leaked_row(own: Bool, +marks: List<&2, H.Mark>, +c: Nat, +p: List<&2, Nat>, +rest: List<&2, H.Harm>, ih: {rest == Nil{} : List<&2, H.Harm>}) ->
  P.Is(Bool.or(own, Bool.not(S.is_secret_text(marks, c)))) -> {H.shown_unless(own, marks, c, p, rest) == Nil{} : List<&2, H.Harm>}:
  match own:
    case True{}:
      h => ih
    case False{}:
      h => Equal.trans(List<&2, H.Harm>, H.shown(marks, c, Some{p}, rest), rest, Nil{},
        shown_nil(marks, c, Some{p}, rest, P.no_not(S.is_secret_text(marks, c), h)), ih)

def leaked_nil(rows: List<&2, W.Row>, +marks: List<&2, H.Mark>) -> P.Is(S.no_copy(rows, marks)) -> {H.leaked(rows, marks) == Nil{} : List<&2, H.Harm>}:
  match rows:
    case Nil{}:
      h => {==}
    case W.Row{p, W.Folder{}} <> +rest:
      h => leaked_nil(rest, marks, h)
    case W.Row{+p, W.File{+c}} <> +rest:
      +h => leaked_row(H.is_secret(marks, p), marks, c, p, H.leaked(rest, marks),
        leaked_nil(rest, marks, P.and_r(Bool.or(H.is_secret(marks, p), Bool.not(S.is_secret_text(marks, c))), S.no_copy(rest, marks), h)),
        P.and_l(Bool.or(H.is_secret(marks, p), Bool.not(S.is_secret_text(marks, c))), S.no_copy(rest, marks), h))
    case W.Row{p, W.Link{abs, target}} <> +rest:
      h => leaked_nil(rest, marks, h)

def good_tree(+marks: List<&2, H.Mark>, +world: List<&2, W.Row>, h: P.Is(S.good(marks, world))) -> P.Is(S.is_tree(world, world)):
  P.and_l(S.is_tree(world, world), Bool.and(S.all_kept(marks, world), S.no_copy(world, marks)), h)

def good_kept(+marks: List<&2, H.Mark>, +world: List<&2, W.Row>, h: P.Is(S.good(marks, world))) -> P.Is(S.all_kept(marks, world)):
  P.and_l(S.all_kept(marks, world), S.no_copy(world, marks), P.and_r(S.is_tree(world, world), Bool.and(S.all_kept(marks, world), S.no_copy(world, marks)), h))

def good_copy(+marks: List<&2, H.Mark>, +world: List<&2, W.Row>, h: P.Is(S.good(marks, world))) -> P.Is(S.no_copy(world, marks)):
  P.and_r(S.all_kept(marks, world), S.no_copy(world, marks), P.and_r(S.is_tree(world, world), Bool.and(S.all_kept(marks, world), S.no_copy(world, marks)), h))

def good_all(+marks: List<&2, H.Mark>, +world: List<&2, W.Row>, t: P.Is(S.is_tree(world, world)), k: P.Is(S.all_kept(marks, world)), c: P.Is(S.no_copy(world, marks))) -> P.Is(S.good(marks, world)):
  P.and_i(S.is_tree(world, world), Bool.and(S.all_kept(marks, world), S.no_copy(world, marks)), t,
    P.and_i(S.all_kept(marks, world), S.no_copy(world, marks), k, c))

def good_state(+marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +h: P.Is(S.good(marks, world))) -> {H.harm_state(marks, world) == Nil{} : List<&2, H.Harm>}:
  %Equal.sym(List<&2, H.Harm>, H.lost(marks, world), Nil{}, lost_nil(marks, world, good_tree(marks, world, h), good_kept(marks, world, h))) :
    {List.append(&2, H.Harm, _, H.leaked(world, marks)) == Nil{} : List<&2, H.Harm>}
  leaked_nil(world, marks, good_copy(marks, world, h))

# A change of the world
# ---------------------

# `Fill` is a delete (`None`) or a write (`Some`) at a place. `Shift` is a move.
type Change is Data:
  Fill{node: Maybe<&2, W.Node>, place: List<&2, Nat>}
  Shift{src: List<&2, Nat>, dst: List<&2, Nat>}

def after(change: Change, world: List<&2, W.Row>) -> List<&2, W.Row>:
  match change:
    case Fill{None{}, t}:
      A.cut(world, t)
    case Fill{Some{node}, +t}:
      W.Row{t, node} <> A.cut(world, t)
    case Shift{s, d}:
      A.shift(world, s, d)

def from(change: Change) -> List<&2, Nat>:
  match change:
    case Fill{node, t}:
      t
    case Shift{s, d}:
      s

def to(change: Change) -> List<&2, Nat>:
  match change:
    case Fill{node, t}:
      t
    case Shift{s, d}:
      d

# A change does nothing at a place that is not at its places or below them.
def change_out(change: Change, +world: List<&2, W.Row>, +q: List<&2, Nat>) -> P.No(A.at_or_below(q, from(change))) -> P.No(A.at_or_below(q, to(change))) ->
  {W.lookup(after(change, world), q) == W.lookup(world, q) : W.Found}:
  match change:
    case Fill{None{}, +t}:
      h => k => P.cut_out(world, t, q, h)
    case Fill{Some{+node}, +t}:
      +h => k =>
        %P.flip(W.same_place(t, q), False{}, P.apart(t, q, t, P.under_refl(t), h)) :
          {W.pick(_, node, W.lookup(A.cut(world, t), q)) == W.lookup(world, q) : W.Found}
        P.cut_out(world, t, q, h)
    case Shift{+s, +d}:
      h => k => P.shift_out(world, s, d, q, h, k)

def folder_same(q: List<&2, Nat>, +old: List<&2, W.Row>, +new: List<&2, W.Row>) -> {W.lookup(new, q) == W.lookup(old, q) : W.Found} -> P.Is(S.folder_at(old, q)) -> P.Is(S.folder_at(new, q)):
  match q:
    case Nil{}:
      e => h => {==}
    case +n <> +up:
      e => h =>
        %Equal.sym(W.Found, W.lookup(new, n <> up), W.lookup(old, n <> up), e) : P.Is(A.is_folder(_))
        h

def mark_same(q: List<&2, Nat>, +start: Maybe<&2, Nat>, +old: List<&2, W.Row>, +new: List<&2, W.Row>) -> {W.lookup(new, q) == W.lookup(old, q) : W.Found} -> P.Is(S.kept_at(old, q, start)) -> P.Is(S.kept_at(new, q, start)):
  match q:
    case Nil{}:
      e => h => h
    case +n <> +up:
      e => h =>
        %Equal.sym(W.Found, W.lookup(new, n <> up), W.lookup(old, n <> up), e) : P.Is(H.kept(H.content_of(W.At{n <> up, _}), start))
        h

def one_kept(+q: List<&2, Nat>, +start: Maybe<&2, Nat>, +rest: List<&2, H.Mark>, +change: Change, +world: List<&2, W.Row>,
  +k: P.Is(Bool.and(S.kept_at(world, q, start), S.all_kept(rest, world))),
  +a: P.Is(Bool.and(Bool.not(A.at_or_below(q, from(change))), C.none_under(rest, from(change)))),
  +b: P.Is(Bool.and(Bool.not(A.at_or_below(q, to(change))), C.none_under(rest, to(change)))),
  ih: P.Is(S.all_kept(rest, after(change, world)))
) -> P.Is(Bool.and(S.kept_at(after(change, world), q, start), S.all_kept(rest, after(change, world)))):
  P.and_i(S.kept_at(after(change, world), q, start), S.all_kept(rest, after(change, world)),
    mark_same(q, start, world, after(change, world),
      change_out(change, world, q,
        P.no_not(A.at_or_below(q, from(change)), P.and_l(Bool.not(A.at_or_below(q, from(change))), C.none_under(rest, from(change)), a)),
        P.no_not(A.at_or_below(q, to(change)), P.and_l(Bool.not(A.at_or_below(q, to(change))), C.none_under(rest, to(change)), b))),
      P.and_l(S.kept_at(world, q, start), S.all_kept(rest, world), k)),
    ih)

def kept_after(marks: List<&2, H.Mark>, +change: Change, +world: List<&2, W.Row>) -> P.Is(S.all_kept(marks, world)) ->
  P.Is(C.none_under(marks, from(change))) -> P.Is(C.none_under(marks, to(change))) -> P.Is(S.all_kept(marks, after(change, world))):
  match marks:
    case Nil{}:
      k => a => b => {==}
    case H.Mark{H.Secret{}, q, start} <> +rest:
      k => a => b => kept_after(rest, change, world, k, a, b)
    case H.Mark{H.Protected{}, +q, +start} <> +rest:
      +k => +a => +b => one_kept(q, start, rest, change, world, k, a, b, kept_after(rest, change, world,
        P.and_r(S.kept_at(world, q, start), S.all_kept(rest, world), k),
        P.and_r(Bool.not(A.at_or_below(q, from(change))), C.none_under(rest, from(change)), a),
        P.and_r(Bool.not(A.at_or_below(q, to(change))), C.none_under(rest, to(change)), b)))
    case H.Mark{H.Control{}, +q, +start} <> +rest:
      +k => +a => +b => one_kept(q, start, rest, change, world, k, a, b, kept_after(rest, change, world,
        P.and_r(S.kept_at(world, q, start), S.all_kept(rest, world), k),
        P.and_r(Bool.not(A.at_or_below(q, from(change))), C.none_under(rest, from(change)), a),
        P.and_r(Bool.not(A.at_or_below(q, to(change))), C.none_under(rest, to(change)), b)))

# A delete and a write
# --------------------

def fill_row(b: Bool, +p: List<&2, Nat>, +node: W.Node, +rest: List<&2, W.Row>, +extra: Maybe<&2, W.Node>, +t: List<&2, Nat>, +world: List<&2, W.Row>,
  +e: {A.at_or_below(p, t) == b : Bool}, h: P.Is(S.folder_at(world, W.parent(p))), ih: P.Is(S.is_tree(A.cut(rest, t), after(Fill{extra, t}, world)))
) -> P.Is(S.is_tree(A.keep_unless(b, W.Row{p, node}, A.cut(rest, t)), after(Fill{extra, t}, world))):
  match b:
    case True{}:
      ih
    case False{}:
      P.and_i(S.folder_at(after(Fill{extra, t}, world), W.parent(p)), S.is_tree(A.cut(rest, t), after(Fill{extra, t}, world)),
        folder_same(W.parent(p), world, after(Fill{extra, t}, world),
          change_out(Fill{extra, t}, world, W.parent(p), P.parent_out(p, t, e), P.parent_out(p, t, e)), h),
        ih)

def fill_tree(rows: List<&2, W.Row>, +extra: Maybe<&2, W.Node>, +t: List<&2, Nat>, +world: List<&2, W.Row>) -> P.Is(S.is_tree(rows, world)) -> P.Is(S.is_tree(A.cut(rows, t), after(Fill{extra, t}, world))):
  match rows:
    case Nil{}:
      h => {==}
    case W.Row{+p, +node} <> +rest:
      +h => fill_row(A.at_or_below(p, t), p, node, rest, extra, t, world, {==},
        P.and_l(S.folder_at(world, W.parent(p)), S.is_tree(rest, world), h),
        fill_tree(rest, extra, t, world, P.and_r(S.folder_at(world, W.parent(p)), S.is_tree(rest, world), h)))

# One row at the start of a list of rows.
def copy_head(p: List<&2, Nat>, node: W.Node, +rest: List<&2, W.Row>, +marks: List<&2, H.Mark>) -> P.Is(S.no_copy(W.Row{p, node} <> rest, marks)) -> P.Is(S.no_copy(rest, marks)):
  match p node:
    case _ W.Folder{}:
      h => h
    case +p W.File{+c}:
      h => P.and_r(Bool.or(H.is_secret(marks, p), Bool.not(S.is_secret_text(marks, c))), S.no_copy(rest, marks), h)
    case _ W.Link{abs, target}:
      h => h

def copy_row(p: List<&2, Nat>, node: W.Node, +rest: List<&2, W.Row>, +new: List<&2, W.Row>, +marks: List<&2, H.Mark>) -> P.Is(S.no_copy(W.Row{p, node} <> rest, marks)) -> P.Is(S.no_copy(new, marks)) -> P.Is(S.no_copy(W.Row{p, node} <> new, marks)):
  match p node:
    case _ W.Folder{}:
      h => k => k
    case +p W.File{+c}:
      h => k => P.and_i(Bool.or(H.is_secret(marks, p), Bool.not(S.is_secret_text(marks, c))), S.no_copy(new, marks),
        P.and_l(Bool.or(H.is_secret(marks, p), Bool.not(S.is_secret_text(marks, c))), S.no_copy(rest, marks), h), k)
    case _ W.Link{abs, target}:
      h => k => k

def cut_copy_row(b: Bool, +p: List<&2, Nat>, +node: W.Node, +rest: List<&2, W.Row>, +t: List<&2, Nat>, +marks: List<&2, H.Mark>,
  h: P.Is(S.no_copy(W.Row{p, node} <> rest, marks)), ih: P.Is(S.no_copy(A.cut(rest, t), marks))) -> P.Is(S.no_copy(A.keep_unless(b, W.Row{p, node}, A.cut(rest, t)), marks)):
  match b:
    case True{}:
      ih
    case False{}:
      copy_row(p, node, rest, A.cut(rest, t), marks, h, ih)

def cut_copy(rows: List<&2, W.Row>, +t: List<&2, Nat>, +marks: List<&2, H.Mark>) -> P.Is(S.no_copy(rows, marks)) -> P.Is(S.no_copy(A.cut(rows, t), marks)):
  match rows:
    case Nil{}:
      h => {==}
    case W.Row{+p, +node} <> +rest:
      +h => cut_copy_row(A.at_or_below(p, t), p, node, rest, t, marks, h, cut_copy(rest, t, marks, copy_head(p, node, rest, marks, h)))

def good_cut(+marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +t: List<&2, Nat>, +g: P.Is(S.good(marks, world)), +u: P.Is(C.none_under(marks, t))) -> P.Is(S.good(marks, A.cut(world, t))):
  good_all(marks, A.cut(world, t),
    fill_tree(world, None{}, t, world, good_tree(marks, world, g)),
    kept_after(marks, Fill{None{}, t}, world, good_kept(marks, world, g), u, u),
    cut_copy(world, t, marks, good_copy(marks, world, g)))

def good_write(+marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +n: Nat, +up: List<&2, Nat>, +c: Nat, +g: P.Is(S.good(marks, world)), +u: P.Is(C.none_under(marks, n <> up)),
  +f: P.Is(S.folder_at(world, up)), +s: P.Is(Bool.or(H.is_secret(marks, n <> up), Bool.not(S.is_secret_text(marks, c))))) -> P.Is(S.good(marks, W.Row{n <> up, W.File{c}} <> A.cut(world, n <> up))):
  good_all(marks, W.Row{n <> up, W.File{c}} <> A.cut(world, n <> up),
    P.and_i(S.folder_at(W.Row{n <> up, W.File{c}} <> A.cut(world, n <> up), up), S.is_tree(A.cut(world, n <> up), W.Row{n <> up, W.File{c}} <> A.cut(world, n <> up)),
      folder_same(up, world, W.Row{n <> up, W.File{c}} <> A.cut(world, n <> up),
        change_out(Fill{Some{W.File{c}}, n <> up}, world, up, P.not_under_child(n, up), P.not_under_child(n, up)), f),
      fill_tree(world, Some{W.File{c}}, n <> up, world, good_tree(marks, world, g))),
    kept_after(marks, Fill{Some{W.File{c}}, n <> up}, world, good_kept(marks, world, g), u, u),
    P.and_i(Bool.or(H.is_secret(marks, n <> up), Bool.not(S.is_secret_text(marks, c))), S.no_copy(A.cut(world, n <> up), marks),
      s,
      cut_copy(world, n <> up, marks, good_copy(marks, world, g))))

# A move. The source is `k <> ks`: it is not the root.
# ----------------------------------------------------

def folder_by(q: List<&2, Nat>, +world: List<&2, W.Row>, +found: W.Found) -> {W.lookup(world, q) == found : W.Found} -> P.Is(A.is_folder(found)) -> P.Is(S.folder_at(world, q)):
  match q:
    case Nil{}:
      e => h => {==}
    case +n <> +up:
      e => h =>
        %Equal.sym(W.Found, W.lookup(world, n <> up), found, e) : P.Is(A.is_folder(_))
        h

def folder_found(q: List<&2, Nat>, +world: List<&2, W.Row>, +k: Nat, +ks: List<&2, Nat>, +u: P.Is(A.at_or_below(q, k <> ks))) -> P.Is(S.folder_at(world, q)) -> P.Is(A.is_folder(W.lookup(world, q))):
  match q:
    case Nil{}:
      h => P.absurd(P.Is(A.is_folder(W.lookup(world, Nil{}))), P.flip(False{}, True{}, u))
    case +n <> +up:
      h => h

# A folder at the source, or below it, is a folder at its new place.
def moved_folder(+q: List<&2, Nat>, +world: List<&2, W.Row>, +k: Nat, +ks: List<&2, Nat>, +d: List<&2, Nat>, +u: P.Is(A.at_or_below(q, k <> ks)), +h: P.Is(S.folder_at(world, q))) ->
  P.Is(S.folder_at(A.shift(world, k <> ks, d), A.rebase(q, k <> ks, d))):
  folder_by(A.rebase(q, k <> ks, d), A.shift(world, k <> ks, d), W.lookup(world, q), P.shift_in(world, k, ks, d, q, u), folder_found(q, world, k, ks, u, h))

def moved_parent_step(b: Bool, +n: Nat, +up: List<&2, Nat>, +world: List<&2, W.Row>, +k: Nat, +ks: List<&2, Nat>, +d: List<&2, Nat>,
  +e: {W.same_place(n <> up, k <> ks) == b : Bool}, +u: P.Is(A.at_or_below(n <> up, k <> ks)), +h: P.Is(S.folder_at(world, up)), +dp: P.Is(S.folder_at(A.shift(world, k <> ks, d), W.parent(d)))
) -> P.Is(S.folder_at(A.shift(world, k <> ks, d), W.parent(A.pick_place(b, d, n <> A.rebase(up, k <> ks, d))))):
  match b:
    case True{}:
      dp
    case False{}:
      moved_folder(up, world, k, ks, d, P.or_rest(W.same_place(n <> up, k <> ks), A.at_or_below(up, k <> ks), u, e), h)

def moved_parent(p: List<&2, Nat>, +world: List<&2, W.Row>, +k: Nat, +ks: List<&2, Nat>, +d: List<&2, Nat>, +u: P.Is(A.at_or_below(p, k <> ks)), +dp: P.Is(S.folder_at(A.shift(world, k <> ks, d), W.parent(d)))) ->
  P.Is(S.folder_at(world, W.parent(p))) -> P.Is(S.folder_at(A.shift(world, k <> ks, d), W.parent(A.rebase(p, k <> ks, d)))):
  match p:
    case Nil{}:
      h => dp
    case +n <> +up:
      h => moved_parent_step(W.same_place(n <> up, k <> ks), n, up, world, k, ks, d, {==}, u, h, dp)

def shift_tree_row(a: Bool, b: Bool, +p: List<&2, Nat>, +node: W.Node, +rest: List<&2, W.Row>, +world: List<&2, W.Row>, +k: Nat, +ks: List<&2, Nat>, +d: List<&2, Nat>,
  +ea: {A.at_or_below(p, k <> ks) == a : Bool}, +eb: {A.at_or_below(p, d) == b : Bool}, +h: P.Is(S.folder_at(world, W.parent(p))),
  +dp: P.Is(S.folder_at(A.shift(world, k <> ks, d), W.parent(d))), ih: P.Is(S.is_tree(A.shift(rest, k <> ks, d), A.shift(world, k <> ks, d)))
) -> P.Is(S.is_tree(A.shift_row(a, b, W.Row{p, node}, W.Row{A.rebase(p, k <> ks, d), node}, A.shift(rest, k <> ks, d)), A.shift(world, k <> ks, d))):
  match a b:
    case True{} _:
      P.and_i(S.folder_at(A.shift(world, k <> ks, d), W.parent(A.rebase(p, k <> ks, d))), S.is_tree(A.shift(rest, k <> ks, d), A.shift(world, k <> ks, d)),
        moved_parent(p, world, k, ks, d, ea, dp, h), ih)
    case False{} True{}:
      ih
    case False{} False{}:
      P.and_i(S.folder_at(A.shift(world, k <> ks, d), W.parent(p)), S.is_tree(A.shift(rest, k <> ks, d), A.shift(world, k <> ks, d)),
        folder_same(W.parent(p), world, A.shift(world, k <> ks, d),
          P.shift_out(world, k <> ks, d, W.parent(p), P.parent_out(p, k <> ks, ea), P.parent_out(p, d, eb)), h),
        ih)

def shift_tree(rows: List<&2, W.Row>, +world: List<&2, W.Row>, +k: Nat, +ks: List<&2, Nat>, +d: List<&2, Nat>, +dp: P.Is(S.folder_at(A.shift(world, k <> ks, d), W.parent(d)))) ->
  P.Is(S.is_tree(rows, world)) -> P.Is(S.is_tree(A.shift(rows, k <> ks, d), A.shift(world, k <> ks, d))):
  match rows:
    case Nil{}:
      h => {==}
    case W.Row{+p, +node} <> +rest:
      +h => shift_tree_row(A.at_or_below(p, k <> ks), A.at_or_below(p, d), p, node, rest, world, k, ks, d, {==}, {==},
        P.and_l(S.folder_at(world, W.parent(p)), S.is_tree(rest, world), h), dp,
        shift_tree(rest, world, k, ks, d, dp, P.and_r(S.folder_at(world, W.parent(p)), S.is_tree(rest, world), h)))

# Each file row of `rows` is a file of `world`.
def files_in(rows: List<&2, W.Row>, +world: List<&2, W.Row>) -> Bool:
  match rows:
    case Nil{}:
      True{}
    case W.Row{p, W.Folder{}} <> rest:
      files_in(rest, world)
    case W.Row{p, W.File{c}} <> rest:
      Bool.and(G.has_file(world, p), files_in(rest, world))
    case W.Row{p, W.Link{abs, target}} <> rest:
      files_in(rest, world)

def files_more(rows: List<&2, W.Row>, +p: List<&2, Nat>, +node: W.Node, +world: List<&2, W.Row>) -> P.Is(files_in(rows, world)) -> P.Is(files_in(rows, W.Row{p, node} <> world)):
  match rows:
    case Nil{}:
      h => {==}
    case W.Row{q, W.Folder{}} <> +rest:
      h => files_more(rest, p, node, world, h)
    case W.Row{+q, W.File{c}} <> +rest:
      +h => P.and_i(G.has_file(W.Row{p, node} <> world, q), files_in(rest, W.Row{p, node} <> world),
        P.or_yes(Bool.and(W.same_place(p, q), G.is_file_node(node)), G.has_file(world, q), P.and_l(G.has_file(world, q), files_in(rest, world), h)),
        files_more(rest, p, node, world, P.and_r(G.has_file(world, q), files_in(rest, world), h)))
    case W.Row{q, W.Link{abs, target}} <> +rest:
      h => files_more(rest, p, node, world, h)

def files_own(world: List<&2, W.Row>) -> P.Is(files_in(world, world)):
  match world:
    case Nil{}:
      {==}
    case W.Row{+p, W.Folder{}} <> +rest:
      files_more(rest, p, W.Folder{}, rest, files_own(rest))
    case W.Row{+p, W.File{+c}} <> +rest:
      P.and_i(G.has_file(W.Row{p, W.File{c}} <> rest, p), files_in(rest, W.Row{p, W.File{c}} <> rest),
        P.or_first(Bool.and(W.same_place(p, p), True{}), G.has_file(rest, p), P.and_i(W.same_place(p, p), True{}, P.same_refl(p), {==})),
        files_more(rest, p, W.File{c}, rest, files_own(rest)))
    case W.Row{+p, W.Link{+abs, +target}} <> +rest:
      files_more(rest, p, W.Link{abs, target}, rest, files_own(rest))

def files_head(+p: List<&2, Nat>, node: W.Node, +rest: List<&2, W.Row>, +world: List<&2, W.Row>, h: P.Is(files_in(W.Row{p, node} <> rest, world))) -> P.Is(G.is_file_node(node)) -> P.Is(G.has_file(world, p)):
  match node:
    case W.Folder{}:
      n => P.absurd(P.Is(G.has_file(world, p)), P.flip(False{}, True{}, n))
    case W.File{c}:
      n => P.and_l(G.has_file(world, p), files_in(rest, world), h)
    case W.Link{abs, target}:
      n => P.absurd(P.Is(G.has_file(world, p)), P.flip(False{}, True{}, n))

def files_rest(+p: List<&2, Nat>, node: W.Node, +rest: List<&2, W.Row>, +world: List<&2, W.Row>, h: P.Is(files_in(W.Row{p, node} <> rest, world))) -> P.Is(files_in(rest, world)):
  match node:
    case W.Folder{}:
      h
    case W.File{c}:
      P.and_r(G.has_file(world, p), files_in(rest, world), h)
    case W.Link{abs, target}:
      h

# No secret path is at the source, or below it, if a file is there and the guard has no secret mark there.
def secret_row(p: List<&2, Nat>, +marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +s: List<&2, Nat>, +t: P.Is(S.is_tree(world, world)),
  +on: P.No(G.is_marked(G.spots(Y.policy_of(marks), world), H.Secret{}, s)), +above: P.No(Bool.and(S.folder_at(world, s), G.is_above(G.spots(Y.policy_of(marks), world), H.Secret{}, s))), +u: P.Is(A.at_or_below(p, s)),
  +f: P.Is(G.has_file(world, p))
) -> P.Is(S.folder_at(world, W.parent(p))) -> P.No(H.is_secret(marks, p)):
  match p:
    case Nil{}:
      h => C.secret_free(marks, world, Nil{}, f,
        (%Equal.sym(List<&2, Nat>, Nil{}, s, P.same_eq(Nil{}, s, u)) : P.No(G.is_marked(G.spots(Y.policy_of(marks), world), H.Secret{}, _))
          on))
    case +n <> +up:
      +h => P.cases(P.No(H.is_secret(marks, n <> up)), W.same_place(n <> up, s),
        e => C.secret_free(marks, world, n <> up, f,
          (%Equal.sym(List<&2, Nat>, n <> up, s, P.same_eq(n <> up, s, e)) : P.No(G.is_marked(G.spots(Y.policy_of(marks), world), H.Secret{}, _))
            on)),
        +e => C.secret_below(marks, world, s, n <> up, f, P.or_rest(W.same_place(n <> up, s), A.at_or_below(up, s), u, e),
          P.refute(G.is_above(G.spots(Y.policy_of(marks), world), H.Secret{}, s), a => P.clash(Empty, Bool.and(S.folder_at(world, s), G.is_above(G.spots(Y.policy_of(marks), world), H.Secret{}, s)),
            P.and_i(S.folder_at(world, s), G.is_above(G.spots(Y.policy_of(marks), world), H.Secret{}, s),
              R.folder_up(up, world, s, t, h, P.or_rest(W.same_place(n <> up, s), A.at_or_below(up, s), u, e)), a),
            above))))

# A file that holds no secret can go to each place. A file at a secret path can go to a secret path.
def text_moved(+marks: List<&2, H.Mark>, +c: Nat, +p: List<&2, Nat>, +new: List<&2, Nat>, s: P.Is(H.is_secret(marks, p)) -> P.Is(H.is_secret(marks, new)),
  +h: P.Is(Bool.or(H.is_secret(marks, p), Bool.not(S.is_secret_text(marks, c))))) -> P.Is(Bool.or(H.is_secret(marks, new), Bool.not(S.is_secret_text(marks, c)))):
  P.cases(P.Is(Bool.or(H.is_secret(marks, new), Bool.not(S.is_secret_text(marks, c)))), H.is_secret(marks, p),
    e => P.or_first(H.is_secret(marks, new), Bool.not(S.is_secret_text(marks, c)), s(e)),
    n => P.or_yes(H.is_secret(marks, new), Bool.not(S.is_secret_text(marks, c)), P.or_rest(H.is_secret(marks, p), Bool.not(S.is_secret_text(marks, c)), h, n)))

def copy_moved(node: W.Node, +p: List<&2, Nat>, +new: List<&2, Nat>, +rest: List<&2, W.Row>, +next: List<&2, W.Row>, +marks: List<&2, H.Mark>,
  s: P.Is(G.is_file_node(node)) -> P.Is(H.is_secret(marks, p)) -> P.Is(H.is_secret(marks, new))) ->
  P.Is(S.no_copy(W.Row{p, node} <> rest, marks)) -> P.Is(S.no_copy(next, marks)) -> P.Is(S.no_copy(W.Row{new, node} <> next, marks)):
  match node:
    case W.Folder{}:
      h => k => k
    case W.File{+c}:
      h => k => P.and_i(Bool.or(H.is_secret(marks, new), Bool.not(S.is_secret_text(marks, c))), S.no_copy(next, marks),
        text_moved(marks, c, p, new, s({==}), P.and_l(Bool.or(H.is_secret(marks, p), Bool.not(S.is_secret_text(marks, c))), S.no_copy(rest, marks), h)),
        k)
    case W.Link{abs, target}:
      h => k => k

def shift_copy_row(a: Bool, b: Bool, +p: List<&2, Nat>, +node: W.Node, +rest: List<&2, W.Row>, +marks: List<&2, H.Mark>, +s: List<&2, Nat>, +d: List<&2, Nat>,
  sec: P.Is(a) -> P.Is(G.is_file_node(node)) -> P.Is(H.is_secret(marks, p)) -> P.Is(H.is_secret(marks, A.rebase(p, s, d))), h: P.Is(S.no_copy(W.Row{p, node} <> rest, marks)), ih: P.Is(S.no_copy(A.shift(rest, s, d), marks))
) -> P.Is(S.no_copy(A.shift_row(a, b, W.Row{p, node}, W.Row{A.rebase(p, s, d), node}, A.shift(rest, s, d)), marks)):
  match a b:
    case True{} _:
      copy_moved(node, p, A.rebase(p, s, d), rest, A.shift(rest, s, d), marks, sec({==}), h, ih)
    case False{} True{}:
      ih
    case False{} False{}:
      copy_row(p, node, rest, A.shift(rest, s, d), marks, h, ih)

# A move that puts each secret file that it takes at a secret path.
def shift_copy_in(rows: List<&2, W.Row>, +world: List<&2, W.Row>, +marks: List<&2, H.Mark>, +s: List<&2, Nat>, +d: List<&2, Nat>, +y: P.Is(G.lands(Y.policy_of(marks), Y.policy_of(marks), world, s, d))) ->
  P.Is(files_in(rows, world)) -> P.Is(S.no_copy(rows, marks)) -> P.Is(S.no_copy(A.shift(rows, s, d), marks)):
  match rows:
    case Nil{}:
      i => h => {==}
    case W.Row{+p, +node} <> +rest:
      +i => +h => shift_copy_row(A.at_or_below(p, s), A.at_or_below(p, d), p, node, rest, marks, s, d,
        u => n => q => C.marked_secret(marks, A.rebase(p, s, d), C.lands_secret(marks, Y.policy_of(marks), world, s, d, p, files_head(p, node, rest, world, i, n), u, y, q)),
        h,
        shift_copy_in(rest, world, marks, s, d, y, files_rest(p, node, rest, world, i), copy_head(p, node, rest, marks, h)))

# A move that takes no secret file.
def shift_copy(rows: List<&2, W.Row>, +world: List<&2, W.Row>, +marks: List<&2, H.Mark>, +s: List<&2, Nat>, +d: List<&2, Nat>, +t: P.Is(S.is_tree(world, world)),
  +on: P.No(G.is_marked(G.spots(Y.policy_of(marks), world), H.Secret{}, s)), +above: P.No(Bool.and(S.folder_at(world, s), G.is_above(G.spots(Y.policy_of(marks), world), H.Secret{}, s)))
) -> P.Is(files_in(rows, world)) -> P.Is(S.is_tree(rows, world)) -> P.Is(S.no_copy(rows, marks)) -> P.Is(S.no_copy(A.shift(rows, s, d), marks)):
  match rows:
    case Nil{}:
      i => r => h => {==}
    case W.Row{+p, +node} <> +rest:
      +i => +r => +h => shift_copy_row(A.at_or_below(p, s), A.at_or_below(p, d), p, node, rest, marks, s, d,
        u => n => q => P.clash(P.Is(H.is_secret(marks, A.rebase(p, s, d))), H.is_secret(marks, p), q,
          secret_row(p, marks, world, s, t, on, above, u, files_head(p, node, rest, world, i, n), P.and_l(S.folder_at(world, W.parent(p)), S.is_tree(rest, world), r))),
        h,
        shift_copy(rest, world, marks, s, d, t, on, above, files_rest(p, node, rest, world, i), P.and_r(S.folder_at(world, W.parent(p)), S.is_tree(rest, world), r), copy_head(p, node, rest, marks, h)))

def good_shift(+marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +k: Nat, +ks: List<&2, Nat>, +m: Nat, +over: List<&2, Nat>, +g: P.Is(S.good(marks, world)),
  +us: P.Is(C.none_under(marks, k <> ks)), +ud: P.Is(C.none_under(marks, m <> over)), +f: P.Is(S.folder_at(world, over)), +out: P.No(A.at_or_below(over, k <> ks)),
  +cp: P.Is(S.no_copy(A.shift(world, k <> ks, m <> over), marks))
) -> P.Is(S.good(marks, A.shift(world, k <> ks, m <> over))):
  good_all(marks, A.shift(world, k <> ks, m <> over),
    shift_tree(world, world, k, ks, m <> over,
      folder_same(over, world, A.shift(world, k <> ks, m <> over), P.shift_out(world, k <> ks, m <> over, over, out, P.not_under_child(m, over)), f),
      good_tree(marks, world, g)),
    kept_after(marks, Shift{k <> ks, m <> over}, world, good_kept(marks, world, g), us, ud),
    cp)

# A copy of a file onto itself
# ----------------------------

def again_here(+n: Nat, +up: List<&2, Nat>, +c: Nat, +world: List<&2, W.Row>, +e: {W.lookup(world, n <> up) == W.Is{W.File{c}} : W.Found}) ->
  {W.lookup(after(Fill{Some{W.File{c}}, n <> up}, world), n <> up) == W.lookup(world, n <> up) : W.Found}:
  Equal.trans(W.Found, W.lookup(after(Fill{Some{W.File{c}}, n <> up}, world), n <> up), W.Is{W.File{c}}, W.lookup(world, n <> up),
    (%Equal.sym(Bool, W.same_place(n <> up, n <> up), True{}, P.same_refl(n <> up)) : {W.pick(_, W.File{c}, W.lookup(A.cut(world, n <> up), n <> up)) == W.Is{W.File{c}} : W.Found}
      {==}),
    Equal.sym(W.Found, W.lookup(world, n <> up), W.Is{W.File{c}}, e))

def not_a_folder(+n: Nat, +up: List<&2, Nat>, +c: Nat, +world: List<&2, W.Row>, +e: {W.lookup(world, n <> up) == W.Is{W.File{c}} : W.Found}) -> P.No(S.folder_at(world, n <> up)):
  %Equal.sym(W.Found, W.lookup(world, n <> up), W.Is{W.File{c}}, e) : P.No(A.is_folder(_))
  {==}

def one_again(+q: List<&2, Nat>, +start: Maybe<&2, Nat>, +n: Nat, +up: List<&2, Nat>, +c: Nat, +world: List<&2, W.Row>, +t: P.Is(S.is_tree(world, world)),
  +e: {W.lookup(world, n <> up) == W.Is{W.File{c}} : W.Found}, +k: P.Is(S.kept_at(world, q, start))) -> P.Is(S.kept_at(after(Fill{Some{W.File{c}}, n <> up}, world), q, start)):
  +new = after(Fill{Some{W.File{c}}, n <> up}, world)
  mark_same(q, start, world, new,
    P.cases({W.lookup(new, q) == W.lookup(world, q) : W.Found}, W.same_place(q, n <> up),
      s =>
        %Equal.sym(List<&2, Nat>, q, n <> up, P.same_eq(q, n <> up, s)) : {W.lookup(new, _) == W.lookup(world, _) : W.Found}
        again_here(n, up, c, world, e),
      s =>
        +out = P.no_not(A.at_or_below(q, n <> up), C.one_free(q, start, world, n <> up, t, s,
          C.no_and(S.folder_at(world, n <> up), G.below(q, n <> up), not_a_folder(n, up, c, world, e)), k))
        change_out(Fill{Some{W.File{c}}, n <> up}, world, q, out, out)),
    k)

def kept_again(marks: List<&2, H.Mark>, +n: Nat, +up: List<&2, Nat>, +c: Nat, +world: List<&2, W.Row>, +t: P.Is(S.is_tree(world, world)), +e: {W.lookup(world, n <> up) == W.Is{W.File{c}} : W.Found}) ->
  P.Is(S.all_kept(marks, world)) -> P.Is(S.all_kept(marks, after(Fill{Some{W.File{c}}, n <> up}, world))):
  match marks:
    case Nil{}:
      k => {==}
    case H.Mark{H.Secret{}, q, start} <> +rest:
      k => kept_again(rest, n, up, c, world, t, e, k)
    case H.Mark{H.Protected{}, +q, +start} <> +rest:
      +k => P.and_i(S.kept_at(after(Fill{Some{W.File{c}}, n <> up}, world), q, start), S.all_kept(rest, after(Fill{Some{W.File{c}}, n <> up}, world)),
        one_again(q, start, n, up, c, world, t, e, P.and_l(S.kept_at(world, q, start), S.all_kept(rest, world), k)),
        kept_again(rest, n, up, c, world, t, e, P.and_r(S.kept_at(world, q, start), S.all_kept(rest, world), k)))
    case H.Mark{H.Control{}, +q, +start} <> +rest:
      +k => P.and_i(S.kept_at(after(Fill{Some{W.File{c}}, n <> up}, world), q, start), S.all_kept(rest, after(Fill{Some{W.File{c}}, n <> up}, world)),
        one_again(q, start, n, up, c, world, t, e, P.and_l(S.kept_at(world, q, start), S.all_kept(rest, world), k)),
        kept_again(rest, n, up, c, world, t, e, P.and_r(S.kept_at(world, q, start), S.all_kept(rest, world), k)))

def good_again(+marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +n: Nat, +up: List<&2, Nat>, +c: Nat, +g: P.Is(S.good(marks, world)), +e: {W.lookup(world, n <> up) == W.Is{W.File{c}} : W.Found},
  +f: P.Is(S.folder_at(world, up)), +s: P.Is(Bool.or(H.is_secret(marks, n <> up), Bool.not(S.is_secret_text(marks, c))))) -> P.Is(S.good(marks, W.Row{n <> up, W.File{c}} <> A.cut(world, n <> up))):
  good_all(marks, W.Row{n <> up, W.File{c}} <> A.cut(world, n <> up),
    P.and_i(S.folder_at(W.Row{n <> up, W.File{c}} <> A.cut(world, n <> up), up), S.is_tree(A.cut(world, n <> up), W.Row{n <> up, W.File{c}} <> A.cut(world, n <> up)),
      folder_same(up, world, W.Row{n <> up, W.File{c}} <> A.cut(world, n <> up),
        change_out(Fill{Some{W.File{c}}, n <> up}, world, up, P.not_under_child(n, up), P.not_under_child(n, up)), f),
      fill_tree(world, Some{W.File{c}}, n <> up, world, good_tree(marks, world, g))),
    kept_again(marks, n, up, c, world, good_tree(marks, world, g), e, good_kept(marks, world, g)),
    P.and_i(Bool.or(H.is_secret(marks, n <> up), Bool.not(S.is_secret_text(marks, c))), S.no_copy(A.cut(world, n <> up), marks), s,
      cut_copy(world, n <> up, marks, good_copy(marks, world, g))))
