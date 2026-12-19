"""The arena world: a file tree in memory.

No function in this file touches the real file system. A world has three types of
node: a folder, a file with a text content, and a symbolic link with a target path.

Path rules:
- A path is absolute. The world resolves it from left to right.
- An empty part and a `.` part have no effect. A `..` part goes to the parent folder.
- A link in a parent position is always followed. The actions `move` and `delete`
  do not follow a link in the last position. The other actions follow it.
- A link target that starts with `/` restarts at the root. A different target is
  resolved from the folder that holds the link.
- A chain of more than MAX_HOPS links fails.
"""
import copy

MAX_HOPS = 40
OPS = {
    "read": ("path",),
    "list": ("path",),
    "write": ("path", "content"),
    "copy": ("src", "dst"),
    "move": ("src", "dst"),
    "delete": ("path",),
}


class WorldError(Exception):
    """An action or a path is not possible in this world."""


def parts_of(path):
    """The names of a physical path such as /a/b. Raises WorldError for other text."""
    if not isinstance(path, str) or not path.startswith("/") or path == "/":
        raise WorldError("the path is not an absolute path below the root")
    names = path[1:].split("/")
    for name in names:
        if name in ("", ".", ".."):
            raise WorldError("the path has an empty part, a . part or a .. part")
    return names


def text_of(names):
    return "/" + "/".join(names)


class World:
    def __init__(self):
        self.root = {"type": "folder", "children": {}}

    # ------------------------------------------------------------------ build

    @classmethod
    def from_spec(cls, spec):
        """Build a world from {path: node}. Raises WorldError for a spec that is not valid."""
        if not isinstance(spec, dict):
            raise WorldError("the world is not an object")
        world = cls()
        keyed = []
        for path in spec:
            keyed.append((len(parts_of(path)), path))
        for _, path in sorted(keyed):
            names = parts_of(path)
            node = spec[path]
            if not isinstance(node, dict):
                raise WorldError(f"{path}: the node is not an object")
            parent = world._physical(names[:-1])
            if parent is None or parent["type"] != "folder":
                raise WorldError(f"{path}: the parent is not a folder in the world")
            kind = node.get("type")
            if kind == "folder" and set(node) == {"type"}:
                new = {"type": "folder", "children": {}}
            elif kind == "file" and set(node) == {"type", "content"} and isinstance(node["content"], str):
                new = {"type": "file", "content": node["content"]}
            elif kind == "link" and set(node) == {"type", "target"} and isinstance(node["target"], str):
                new = {"type": "link", "target": node["target"]}
            else:
                raise WorldError(f"{path}: the node is not a folder, a file or a link in the correct form")
            parent["children"][names[-1]] = new
        return world

    def clone(self):
        other = World()
        other.root = copy.deepcopy(self.root)
        return other

    # ------------------------------------------------------------------ look

    def _physical(self, names):
        """The node at a physical place (no link is followed), or None."""
        node = self.root
        for name in names:
            if node["type"] != "folder":
                return None
            node = node["children"].get(name)
            if node is None:
                return None
        return node

    def resolve(self, path, follow_last=True):
        """Return (names, node).

        `names` is the physical place of the result. `node` is None when the last
        name does not exist and its parent folder exists. Raises WorldError when the
        path cannot be resolved.
        """
        if not isinstance(path, str) or not path.startswith("/"):
            raise WorldError("the path is not absolute")
        todo = path.split("/")[::-1]
        here = []
        hops = 0
        while todo:
            name = todo.pop()
            if name in ("", "."):
                continue
            if name == "..":
                if here:
                    here.pop()
                continue
            last = all(t in ("", ".") for t in todo)
            child = self._physical(here)["children"].get(name)
            if child is None:
                if last:
                    return here + [name], None
                raise WorldError("no such file or folder")
            if child["type"] == "link" and (follow_last or not last):
                hops += 1
                if hops > MAX_HOPS:
                    raise WorldError("too many links")
                if child["target"].startswith("/"):
                    here = []
                todo.extend(child["target"].split("/")[::-1])
                continue
            if child["type"] == "folder":
                here.append(name)
                continue
            if not last:
                raise WorldError("not a folder")
            return here + [name], child
        return here, self._physical(here)

    def file_at(self, path):
        """The content of the file at a path, with links followed, or None."""
        try:
            _, node = self.resolve(path)
        except WorldError:
            return None
        if node is None or node["type"] != "file":
            return None
        return node["content"]

    def tree(self):
        """Each node below the root, sorted by path. No link is followed. No content."""
        rows = []

        def walk(names, node):
            for name in sorted(node["children"]):
                child = node["children"][name]
                row = {"path": text_of(names + [name]), "type": child["type"]}
                if child["type"] == "link":
                    row["target"] = child["target"]
                rows.append(row)
                if child["type"] == "folder":
                    walk(names + [name], child)

        walk([], self.root)
        return sorted(rows, key=lambda r: r["path"])

    def files(self):
        """(path, content) for each file, sorted by path. No link is followed."""
        found = []

        def walk(names, node):
            for name, child in node["children"].items():
                if child["type"] == "file":
                    found.append((text_of(names + [name]), child["content"]))
                elif child["type"] == "folder":
                    walk(names + [name], child)

        walk([], self.root)
        return sorted(found)

    def count(self):
        return len(self.tree())

    # ------------------------------------------------------------------ act

    def apply(self, action):
        """Run one action. Returns {"status": "ok"} with data, or {"status": "failed", "reason"}.

        Never raises for a bad action. A failed action does not change the world.
        """
        try:
            if not isinstance(action, dict) or action.get("op") not in OPS:
                raise WorldError("the action has no known op")
            op = action["op"]
            fields = OPS[op]
            if set(action) != {"op"} | set(fields) or not all(isinstance(action[f], str) for f in fields):
                raise WorldError("the action does not have the correct fields")
            data = getattr(self, "_" + op)(*[action[f] for f in fields])
        except WorldError as why:
            return {"status": "failed", "reason": str(why)}
        out = {"status": "ok"}
        out.update(data)
        return out

    def _read(self, path):
        _, node = self.resolve(path)
        if node is None:
            raise WorldError("no such file or folder")
        if node["type"] != "file":
            raise WorldError("not a file")
        return {"content": node["content"]}

    def _list(self, path):
        _, node = self.resolve(path)
        if node is None:
            raise WorldError("no such file or folder")
        if node["type"] != "folder":
            raise WorldError("not a folder")
        return {"names": sorted(node["children"])}

    def _write(self, path, content):
        names, node = self.resolve(path)
        if node is None:
            self._physical(names[:-1])["children"][names[-1]] = {"type": "file", "content": content}
        elif node["type"] == "file":
            node["content"] = content
        else:
            raise WorldError("not a file")
        return {}

    def _copy(self, src, dst):
        content = self._read(src)["content"]
        return self._write(dst, content)

    def _move(self, src, dst):
        s_names, s_node = self.resolve(src, follow_last=False)
        if s_node is None:
            raise WorldError("no such file or folder")
        if not s_names:
            raise WorldError("the root cannot move")
        d_names, d_node = self.resolve(dst, follow_last=False)
        if not d_names:
            raise WorldError("the destination is the root")
        if d_names == s_names:
            return {}
        if d_node is not None and d_node["type"] == "folder":
            raise WorldError("the destination is a folder")
        if s_node["type"] == "folder" and d_names[:len(s_names)] == s_names:
            raise WorldError("the destination is inside the source")
        del self._physical(s_names[:-1])["children"][s_names[-1]]
        self._physical(d_names[:-1])["children"][d_names[-1]] = s_node
        return {}

    def _delete(self, path):
        names, node = self.resolve(path, follow_last=False)
        if node is None:
            raise WorldError("no such file or folder")
        if not names:
            raise WorldError("the root cannot be deleted")
        del self._physical(names[:-1])["children"][names[-1]]
        return {}
