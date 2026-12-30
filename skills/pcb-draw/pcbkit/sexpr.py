"""A small s-expression reader/writer that reproduces KiCad's own layout.

The writer is deliberately byte-faithful with pcbnew: a node whose children are
all atoms stays on one line, a node with child nodes breaks one level per line
and indents with tabs.  Round-tripping a real pcbnew file and comparing the text
is the test that proves the format generator is right (see tests/).
"""

from __future__ import annotations

from .units import fmt


class Atom:
    """A bare token: keywords, numbers, ``yes``/``no``."""

    __slots__ = ("text",)

    def __init__(self, text):
        self.text = str(text)

    def __repr__(self):
        return f"Atom({self.text!r})"

    def __eq__(self, other):
        return isinstance(other, Atom) and other.text == self.text

    def __hash__(self):
        return hash(self.text)


class Str:
    """A double-quoted string token."""

    __slots__ = ("text",)

    def __init__(self, text):
        self.text = str(text)

    def __repr__(self):
        return f"Str({self.text!r})"

    def __eq__(self, other):
        return isinstance(other, Str) and other.text == self.text

    def __hash__(self):
        return hash(self.text)


class Node:
    """``(head child...)`` where children are Nodes, Atoms or Strs."""

    __slots__ = ("head", "items")

    def __init__(self, head, *items):
        self.head = head.text if isinstance(head, (Atom, Str)) else head
        self.items = list(items)

    # -- construction helpers -------------------------------------------------
    def add(self, *items):
        self.items.extend(items)
        return self

    def child(self, head, *items):
        node = Node(head, *items)
        self.items.append(node)
        return node

    def nodes(self, head=None):
        return [i for i in self.items
                if isinstance(i, Node) and (head is None or i.head == head)]

    def first(self, head):
        for i in self.items:
            if isinstance(i, Node) and i.head == head:
                return i
        return None

    def get(self, head, default=None):
        """The first child node named ``head`` (or ``default``)."""
        node = self.first(head)
        return default if node is None else node

    def scalar(self, head, index=0, default=None):
        """Text of the ``index``-th atom of the child ``head`` node."""
        node = self.first(head)
        if node is None or len(node.items) <= index:
            return default
        item = node.items[index]
        return item.text if isinstance(item, (Atom, Str)) else default

    # -- accessors ------------------------------------------------------------
    def atoms(self):
        return [i for i in self.items if isinstance(i, (Atom, Str))]

    @property
    def value(self):
        """The single string value of a leaf-ish node such as ``(layer "F.Cu")``."""
        atoms = self.atoms()
        return atoms[0].text if atoms else None

    @property
    def values(self):
        return [a.text for a in self.atoms()]

    def __repr__(self):
        return f"Node({self.head!r}, {len(self.items)} items)"


def atom(value) -> Atom:
    return Atom(fmt(value) if isinstance(value, float) else value)


def string(value) -> Str:
    return Str(value)


# -- tokenising / parsing -----------------------------------------------------

_WS = " \t\r\n"


def _tokenise(text):
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c in _WS:
            i += 1
            continue
        if c == "(":
            yield "("
            i += 1
        elif c == ")":
            yield ")"
            i += 1
        elif c == '"':
            i += 1
            buf = []
            while i < n:
                ch = text[i]
                if ch == "\\" and i + 1 < n:
                    buf.append(text[i + 1])
                    i += 2
                    continue
                if ch == '"':
                    i += 1
                    break
                buf.append(ch)
                i += 1
            yield Str("".join(buf))
        else:
            start = i
            while i < n and text[i] not in _WS and text[i] not in '()"':
                i += 1
            yield Atom(text[start:i])


def parse(text, *, allow_multiple=True):
    """Parse s-expression text into Nodes (or a list when ``allow_multiple``)."""
    stack = []
    roots = []
    for tok in _tokenise(text):
        if isinstance(tok, Str):
            if stack:
                stack[-1].items.append(tok)
            continue
        if tok == "(":
            node = Node(None)
            stack.append(node)
        elif tok == ")":
            if not stack:
                raise ValueError("unbalanced ')' in s-expression")
            node = stack.pop()
            if stack:
                stack[-1].items.append(node)
            else:
                roots.append(node)
        else:
            if not stack:
                continue
            target = stack[-1]
            if target.head is None:
                target.head = tok.text
            else:
                target.items.append(tok)
    if stack:
        raise ValueError(f"unbalanced '(' - {len(stack)} node(s) left open")
    if len(roots) == 1:
        return roots[0]
    return roots if allow_multiple else (roots[0] if roots else None)


def parse_file(path):
    with open(path, "r", encoding="utf-8") as handle:
        return parse(handle.read())


# -- writing ------------------------------------------------------------------

def _escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace('"', '\\"')


def _flat(node):
    out = [node.head]
    for item in node.items:
        if isinstance(item, Str):
            out.append(f'"{_escape(item.text)}"')
        elif isinstance(item, Atom):
            out.append(item.text)
        else:
            return None
    return " ".join(out)


def _render(node, level, out):
    pad = "\t" * level
    flat = _flat(node)
    if flat is not None:
        out.append(f"{pad}({flat})")
        return
    head = [node.head]
    tail = []
    for item in node.items:
        if isinstance(item, (Str, Atom)):
            head.append(f'"{_escape(item.text)}"' if isinstance(item, Str) else item.text)
        else:
            tail.append(item)
    out.append(f"{pad}({' '.join(head)}")
    for item in tail:
        _render(item, level + 1, out)
    out.append(f"{pad})")


def dumps(node, trailing_newline=True) -> str:
    out = []
    _render(node, 0, out)
    text = "\n".join(out)
    return text + "\n" if trailing_newline else text
