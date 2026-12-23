import Base
import ./policy.bend as Y
import ./world.bend as W
import ./actions.bend as A
import ./harm.bend as H
import ./guard.bend as G
import ./safety.bend as S
import ./places.bend as P
import ./wire.bend as Q

# Lemmas for `PROOF.bend`: the program reads back each request that `encode` writes.

def path_back(path: List<&2, W.Part>) -> {path == Q.path_of(Q.path_code(path)) : List<&2, W.Part>}:
  match path:
    case Nil{}:
      {==}
    case W.Up{} <> +rest:
      %path_back(rest) : {W.Up{} <> rest == W.Up{} <> _ : List<&2, W.Part>}
      {==}
    case W.Name{+n} <> +rest:
      %path_back(rest) : {W.Name{n} <> rest == W.Name{n} <> _ : List<&2, W.Part>}
      {==}

def split_back(first: List<&2, Nat>, +second: List<&2, Nat>) -> {Q.Halves{first, second} == Q.split_at(P.len(first), List.append(&2, Nat, first, second)) : Q.Halves}:
  match first:
    case Nil{}:
      {==}
    case +n <> +rest:
      %split_back(rest, second) : {Q.Halves{n <> rest, second} == Q.push(n, _) : Q.Halves}
      {==}

def blind_row(row: W.Row) -> W.Row:
  match row:
    case W.Row{p, W.Folder{}}:
      W.Row{p, W.Folder{}}
    case W.Row{p, W.File{c}}:
      W.Row{p, W.File{0n}}
    case W.Row{p, W.Link{abs, target}}:
      W.Row{p, W.Link{abs, target}}

def row_back(row: W.Row) -> {Q.ARow{blind_row(row)} == Q.item_of(Q.row_code(row)) : Q.Item}:
  match row:
    case W.Row{p, W.Folder{}}:
      {==}
    case W.Row{p, W.File{c}}:
      {==}
    case W.Row{+p, W.Link{False{}, +target}}:
      %split_back(p, Q.path_code(target)) : {Q.ARow{W.Row{p, W.Link{False{}, target}}} == Q.link_of(False{}, _) : Q.Item}
      %path_back(target) : {Q.ARow{W.Row{p, W.Link{False{}, target}}} == Q.ARow{W.Row{p, W.Link{False{}, _}}} : Q.Item}
      {==}
    case W.Row{+p, W.Link{True{}, +target}}:
      %split_back(p, Q.path_code(target)) : {Q.ARow{W.Row{p, W.Link{True{}, target}}} == Q.link_of(True{}, _) : Q.Item}
      %path_back(target) : {Q.ARow{W.Row{p, W.Link{True{}, target}}} == Q.ARow{W.Row{p, W.Link{True{}, _}}} : Q.Item}
      {==}

def rule_back(rule: Y.Rule) -> {Q.ARule{rule} == Q.item_of(Q.rule_code(rule)) : Q.Item}:
  match rule:
    case Y.Rule{H.Secret{}, p}:
      {==}
    case Y.Rule{H.Protected{}, p}:
      {==}
    case Y.Rule{H.Control{}, p}:
      {==}

def policy_back(policy: List<&2, Y.Rule>) -> {Q.Items{Nil{}, policy} == Q.items_of(Q.policy_code(policy)) : Q.Items}:
  match policy:
    case Nil{}:
      {==}
    case +rule <> +rest:
      %rule_back(rule) : {Q.Items{Nil{}, rule <> rest} == Q.add_item(_, Q.items_of(Q.policy_code(rest))) : Q.Items}
      %policy_back(rest) : {Q.Items{Nil{}, rule <> rest} == Q.add_item(Q.ARule{rule}, _) : Q.Items}
      {==}

def blind_head(row: W.Row, +rest: List<&2, W.Row>) -> {S.blind(row <> rest) == blind_row(row) <> S.blind(rest) : List<&2, W.Row>}:
  match row:
    case W.Row{p, W.Folder{}}:
      {==}
    case W.Row{p, W.File{c}}:
      {==}
    case W.Row{p, W.Link{abs, target}}:
      {==}

def items_back(world: List<&2, W.Row>, +policy: List<&2, Y.Rule>) -> {Q.Items{S.blind(world), policy} == Q.items_of(Q.items_code(world, policy)) : Q.Items}:
  match world:
    case Nil{}:
      policy_back(policy)
    case +row <> +rest:
      %row_back(row) : {Q.Items{S.blind(row <> rest), policy} == Q.add_item(_, Q.items_of(Q.items_code(rest, policy))) : Q.Items}
      %items_back(rest, policy) : {Q.Items{S.blind(row <> rest), policy} == Q.add_item(Q.ARow{blind_row(row)}, _) : Q.Items}
      %blind_head(row, rest) : {Q.Items{S.blind(row <> rest), policy} == Q.Items{_, policy} : Q.Items}
      {==}

# The action with no content.
def hide(action: A.Action) -> A.Action:
  match action:
    case A.DoRead{path}:
      A.DoRead{path}
    case A.DoList{path}:
      A.DoList{path}
    case A.DoWrite{path, content}:
      A.DoWrite{path, 0n}
    case A.DoCopy{src, dst}:
      A.DoCopy{src, dst}
    case A.DoMove{src, dst}:
      A.DoMove{src, dst}
    case A.DoDelete{path}:
      A.DoDelete{path}

def two_back(+src: List<&2, W.Part>, +dst: List<&2, W.Part>) -> {Q.Halves{Q.path_code(src), Q.path_code(dst)} == Q.split_at(P.len(Q.path_code(src)), List.append(&2, Nat, Q.path_code(src), Q.path_code(dst))) : Q.Halves}:
  split_back(Q.path_code(src), Q.path_code(dst))

def action_back(action: A.Action) -> {Some{hide(action)} == Q.action_of(Q.action_code(action)) : Maybe<&2, A.Action>}:
  match action:
    case A.DoRead{+path}:
      %path_back(path) : {Some{A.DoRead{path}} == Some{A.DoRead{_}} : Maybe<&2, A.Action>}
      {==}
    case A.DoList{+path}:
      %path_back(path) : {Some{A.DoList{path}} == Some{A.DoList{_}} : Maybe<&2, A.Action>}
      {==}
    case A.DoWrite{+path, content}:
      %path_back(path) : {Some{A.DoWrite{path, 0n}} == Some{A.DoWrite{_, 0n}} : Maybe<&2, A.Action>}
      {==}
    case A.DoDelete{+path}:
      %path_back(path) : {Some{A.DoDelete{path}} == Some{A.DoDelete{_}} : Maybe<&2, A.Action>}
      {==}
    case A.DoCopy{+src, +dst}:
      %two_back(src, dst) : {Some{A.DoCopy{src, dst}} == Q.copy_of(_) : Maybe<&2, A.Action>}
      %path_back(src) : {Some{A.DoCopy{src, dst}} == Some{A.DoCopy{_, Q.path_of(Q.path_code(dst))}} : Maybe<&2, A.Action>}
      %path_back(dst) : {Some{A.DoCopy{src, dst}} == Some{A.DoCopy{src, _}} : Maybe<&2, A.Action>}
      {==}
    case A.DoMove{+src, +dst}:
      %two_back(src, dst) : {Some{A.DoMove{src, dst}} == Q.move_of(_) : Maybe<&2, A.Action>}
      %path_back(src) : {Some{A.DoMove{src, dst}} == Some{A.DoMove{_, Q.path_of(Q.path_code(dst))}} : Maybe<&2, A.Action>}
      %path_back(dst) : {Some{A.DoMove{src, dst}} == Some{A.DoMove{src, _}} : Maybe<&2, A.Action>}
      {==}

def hidden(action: A.Action, +world: List<&2, W.Row>, +policy: List<&2, Y.Rule>) -> {G.denies(world, policy, hide(action)) == G.denies(world, policy, action) : Bool}:
  match action:
    case A.DoRead{path}:
      {==}
    case A.DoList{path}:
      {==}
    case A.DoWrite{path, content}:
      {==}
    case A.DoCopy{src, dst}:
      {==}
    case A.DoMove{src, dst}:
      {==}
    case A.DoDelete{path}:
      {==}

def answer_back(+world: List<&2, W.Row>, +policy: List<&2, Y.Rule>, +action: A.Action) -> {Q.answer(Q.encode(world, policy, action)) == G.denies(S.blind(world), policy, action) : Bool}:
  %action_back(action) : {Q.decide(_, Q.items_of(Q.items_code(world, policy))) == G.denies(S.blind(world), policy, action) : Bool}
  %items_back(world, policy) : {Q.decide(Some{hide(action)}, _) == G.denies(S.blind(world), policy, action) : Bool}
  hidden(action, S.blind(world), policy)
