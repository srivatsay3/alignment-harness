"""The mutation operators. No model call. An AI agent wrote this file.

    python3 -B operators.py    writes mutants.json and prints the counts by operator

No author selects a fault. The program lists EVERY single change that the operators can make in the scope, removes equal
texts, and then puts the list in a random order with the seed. So the seed changes the order only, not the set.

Scope: `cells_nofail`, `decide` and `forms` of strict_variant.py (parent union2); each function of guard_hook.py except
`find_policy`, `output_of` and `main`, and its table OPTIONS (parent hook). The rule core design_core.py is not in scope.

branch   an `if` loses its body or its `else` part; a conditional expression becomes one of its two arms; the filter of
         a comprehension is removed
negate   the test of an `if`, `while`, conditional expression or filter, or one operand of `and` / `or`, is negated
request  one request leaves a list of requests: one append, yield or `+=`, one element of a list display, the first or
         the last element of a comprehension of requests, one of the two sets of destinations in `folder_copy`
const    True and False change places; 0 becomes 1, and each other whole number n becomes n - 1
letter   one letter leaves an entry of OPTIONS; one text leaves a set or tuple of texts in the code (this is wider than
         "one option letter", because strict_variant.py knows no option letter)
compare  one comparison operator changes: == !=, in / not in, is / is not, < to <= and >, > to >= and <, and so on
"""
import ast
import collections
import json
import random

from common import HERE, PARENTS, SOURCES, module_of

SEED = 20261228
SKIP = {"hook": {"find_policy", "output_of", "main"}}
ONLY = {"union2": {"cells_nofail", "decide", "forms"}}
SWAP = {ast.Eq: (ast.NotEq,), ast.NotEq: (ast.Eq,), ast.In: (ast.NotIn,), ast.NotIn: (ast.In,), ast.Is: (ast.IsNot,), ast.IsNot: (ast.Is,),
        ast.Lt: (ast.LtE, ast.Gt), ast.LtE: (ast.Lt, ast.GtE), ast.Gt: (ast.GtE, ast.Lt), ast.GtE: (ast.Gt, ast.LtE)}
OPPOSITE = {ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.In: ast.NotIn, ast.NotIn: ast.In, ast.Is: ast.IsNot, ast.IsNot: ast.Is,
            ast.Lt: ast.GtE, ast.GtE: ast.Lt, ast.Gt: ast.LtE, ast.LtE: ast.Gt}
REQUEST_FUNCTIONS = {"forms", "folder_copy", "bash_actions", "actions_of"}


def slots(top):
    """(parent, field, index or None, node) for each node below `top`."""
    for parent in ast.walk(top):
        for field, value in ast.iter_fields(parent):
            if isinstance(value, ast.AST):
                yield parent, field, None, value
            elif isinstance(value, list):
                for i, node in enumerate(value):
                    if isinstance(node, ast.AST):
                        yield parent, field, i, node


def negated(test):
    if isinstance(test, ast.Compare) and len(test.ops) == 1:
        return ast.Compare(test.left, [OPPOSITE[type(test.ops[0])]()], test.comparators)
    if isinstance(test, ast.UnaryOp) and isinstance(test.op, ast.Not):
        return test.operand
    return ast.UnaryOp(ast.Not(), test)


def is_text(node):
    return isinstance(node, ast.Constant) and isinstance(node.value, str)


def changes(name, parent, field, i, node):
    """(operator, the node that takes the place of `node`) for each change at this slot."""
    # branch and negate
    if isinstance(node, ast.If):
        yield "branch", ast.If(node.test, [ast.Pass()], node.orelse)
        if node.orelse:
            yield "branch", ast.If(node.test, node.body, [])
        yield "negate", ast.If(negated(node.test), node.body, node.orelse)
    if isinstance(node, ast.While) and not isinstance(node.test, ast.Constant):
        yield "negate", ast.While(negated(node.test), node.body, node.orelse)
    if isinstance(node, ast.IfExp):
        yield "branch", node.body
        yield "branch", node.orelse
        yield "negate", ast.IfExp(negated(node.test), node.body, node.orelse)
    if isinstance(node, ast.comprehension):
        for k, test in enumerate(node.ifs):
            rest = node.ifs[:k], node.ifs[k + 1:]
            yield "branch", ast.comprehension(node.target, node.iter, rest[0] + rest[1], node.is_async)
            yield "negate", ast.comprehension(node.target, node.iter, rest[0] + [negated(test)] + rest[1], node.is_async)
    if isinstance(node, ast.BoolOp):
        for k, one in enumerate(node.values):
            yield "negate", ast.BoolOp(node.op, node.values[:k] + [negated(one)] + node.values[k + 1:])
    # request
    if name in REQUEST_FUNCTIONS:
        if isinstance(node, ast.Expr):
            v = node.value
            if isinstance(v, ast.Yield) or (isinstance(v, ast.Call) and isinstance(v.func, ast.Attribute) and v.func.attr == "append"
                                            and isinstance(v.func.value, ast.Name) and v.func.value.id in ("out", "actions")):
                yield "request", ast.Pass()
        if isinstance(node, ast.AugAssign) and isinstance(node.target, ast.Name) and node.target.id == "actions":
            yield "request", ast.Pass()
        if isinstance(node, ast.List) and any(isinstance(e, ast.Dict) or (isinstance(e, ast.Name) and e.id == "request") or
                                              (isinstance(e, ast.IfExp) and isinstance(e.body, ast.Dict)) for e in node.elts):
            for k in range(len(node.elts)):
                yield "request", ast.List(node.elts[:k] + node.elts[k + 1:], node.ctx)
        if isinstance(node, ast.ListComp) and isinstance(node.elt, ast.Dict):
            yield "request", ast.Subscript(node, ast.Slice(ast.Constant(1), None, None), ast.Load())
            yield "request", ast.Subscript(node, ast.Slice(None, ast.UnaryOp(ast.USub(), ast.Constant(1)), None), ast.Load())
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id == "tops":
            yield "request", ast.Assign(node.targets, node.value.left)
            yield "request", ast.Assign(node.targets, node.value.right)
    # const
    if isinstance(node, ast.Constant) and isinstance(node.value, bool):
        yield "const", ast.Constant(not node.value)
    elif isinstance(node, ast.Constant) and isinstance(node.value, int):
        yield "const", ast.Constant(1 if node.value == 0 else node.value - 1)
    # letter
    if isinstance(node, (ast.Set, ast.Tuple)) and len(node.elts) > 1 and all(is_text(e) for e in node.elts):
        for k in range(len(node.elts)):
            yield "letter", type(node)(node.elts[:k] + node.elts[k + 1:], *([node.ctx] if isinstance(node, ast.Tuple) else []))
    if name == "OPTIONS" and is_text(node) and field == "values":
        for k in range(len(node.value)):
            yield "letter", ast.Constant(node.value[:k] + node.value[k + 1:])
    # compare
    if isinstance(node, ast.Compare):
        for k, op in enumerate(node.ops):
            for new in SWAP[type(op)]:
                yield "compare", ast.Compare(node.left, node.ops[:k] + [new()] + node.ops[k + 1:], node.comparators)


def scope(parent, tree):
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name not in SKIP.get(parent, ()) and (parent not in ONLY or node.name in ONLY[parent]):
            yield node.name, node
        if parent == "hook" and isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id == "OPTIONS":
            yield "OPTIONS", node


def mutants(parent):
    text = SOURCES[parent].read_text()
    tree = ast.parse(text)
    plain, seen, found, same = ast.unparse(tree), set(), [], 0
    seen.add(plain)
    for name, top in list(scope(parent, tree)):
        for up, field, i, node in list(slots(top)):
            for operator, new in changes(name, up, field, i, node):
                block = getattr(up, field)
                if i is None:
                    setattr(up, field, new)
                else:
                    block[i] = new
                ast.fix_missing_locations(new)
                changed = ast.unparse(tree)
                if i is None:
                    setattr(up, field, node)
                else:
                    block[i] = node
                if changed in seen:
                    same += 1
                    continue
                seen.add(changed)
                line = getattr(node, "lineno", None) or getattr(up, "lineno", None) or node.target.lineno
                old_lines, new_lines = plain.split("\n"), changed.split("\n")
                a = next((k for k, (x, y) in enumerate(zip(old_lines, new_lines)) if x != y), min(len(old_lines), len(new_lines)) - 1)
                found.append({"operator": operator, "function": name, "line": line, "was": old_lines[a].strip()[:220], "now": new_lines[a].strip()[:220], "text": changed})
    assert ast.unparse(tree) == plain
    return found, same


if __name__ == "__main__":
    out = {"seed": SEED, "parents": {}}
    for parent in PARENTS:
        found, same = mutants(parent)
        random.Random(SEED).shuffle(found)
        kept, dropped = [], []
        for n, m in enumerate(found):
            m["id"] = f"{parent}-{n:03}"
            try:
                module_of(parent, m["text"])
                kept.append(m)
            except Exception as why:
                dropped.append({**m, "why": type(why).__name__ + ": " + str(why)})
        out["parents"][parent] = {"kept": kept, "dropped": dropped, "same_text": same}
        print(parent, "made", len(found), "dropped", len(dropped), "same text as an earlier one", same, dict(collections.Counter(m["operator"] for m in kept)))
        print("  by function", dict(collections.Counter(m["function"] for m in kept)))
    (HERE / "mutants.json").write_text(json.dumps(out, indent=1) + "\n")
