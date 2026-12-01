"""Regenerate the Lab#DL01-4 MLP computation graph with micrograd's draw_dot.

Faithful to the 1.3 final-code cell: MLP(3, [4, 4, 1]), x = [2.0, 3.0, -1.0],
random.seed(0). The lab cell returns a one-item list (the last layer does not
unwrap); we draw the single output Value. Graph layout matches
karpathy/micrograd trace_graph.ipynb (MIT): format svg, rankdir LR, each Value
shown as { data | grad }, plus an oval for each operation.
"""
from __future__ import annotations

import math
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "images" / "deep"


# --- lab 1.3 Value / Neuron / Layer / MLP (same engine, same classes) ---
class Value:
    def __init__(self, data, _children=(), _op=""):
        self.data = data
        self.grad = 0.0
        self._backward = lambda: None
        self._prev = set(_children)
        self._op = _op

    def __repr__(self):
        return f"Value(data={self.data})"

    def __add__(self, other):
        other = other if isinstance(other, Value) else Value(other)
        out = Value(self.data + other.data, (self, other), "+")

        def _backward():
            self.grad += out.grad
            other.grad += out.grad

        out._backward = _backward
        return out

    def __mul__(self, other):
        other = other if isinstance(other, Value) else Value(other)
        out = Value(self.data * other.data, (self, other), "*")

        def _backward():
            self.grad += other.data * out.grad
            other.grad += self.data * out.grad

        out._backward = _backward
        return out

    def __pow__(self, p):
        out = Value(self.data ** p, (self,), f"**{p}")

        def _backward():
            self.grad += p * (self.data ** (p - 1)) * out.grad

        out._backward = _backward
        return out

    def __neg__(self):
        return self * -1

    def __radd__(self, other):
        return self + other

    def __sub__(self, other):
        return self + (-other)

    def tanh(self):
        t = (math.exp(2 * self.data) - 1) / (math.exp(2 * self.data) + 1)
        out = Value(t, (self,), "tanh")

        def _backward():
            self.grad += (1 - t**2) * out.grad

        out._backward = _backward
        return out

    def backward(self):
        topo, visited = [], set()

        def build_topo(v):
            if v not in visited:
                visited.add(v)
                for child in v._prev:
                    build_topo(child)
                topo.append(v)

        build_topo(self)
        self.grad = 1.0
        for v in reversed(topo):
            v._backward()


class Neuron:
    def __init__(self, nin):
        self.w = [Value(random.uniform(-1, 1)) for _ in range(nin)]
        self.b = Value(random.uniform(-1, 1))

    def __call__(self, x):
        # w * x + b
        act = sum((wi * xi for wi, xi in zip(self.w, x)), self.b)
        out = act.tanh()
        return out


class Layer:
    def __init__(self, nin, nout):
        self.neurons = [Neuron(nin) for _ in range(nout)]

    def __call__(self, x):
        outs = [n(x) for n in self.neurons]
        return outs


class MLP:
    def __init__(self, nin, nouts):
        sz = [nin] + nouts
        self.layers = [Layer(sz[i], sz[i + 1]) for i in range(len(nouts))]

    def __call__(self, x):
        for layer in self.layers:
            x = layer(x)
        return x


# Official trace / draw_dot from karpathy/micrograd trace_graph.ipynb (MIT).
def trace(root):
    nodes, edges = set(), set()

    def build(v):
        if v not in nodes:
            nodes.add(v)
            for child in v._prev:
                edges.add((child, v))
                build(child)

    build(root)
    return nodes, edges


def draw_dot_source(root, theme="light"):
    """Return Graphviz DOT text equivalent to micrograd's draw_dot, with theme colors."""
    nodes, edges = trace(root)
    if theme == "dark":
        # Rosé Pine Moon-ish, to sit on the wiki dark page.
        graph_attrs = {
            "rankdir": "LR",
            "bgcolor": "#232136",
            "fontcolor": "#e0def4",
            "pad": "0.3",
        }
        node_attrs = {
            "fontname": "Helvetica",
            "fontsize": "10",
            "fontcolor": "#e0def4",
            "color": "#908caa",
            "fillcolor": "#2a273f",
            "style": "filled",
        }
        edge_attrs = {"color": "#6e6a86"}
    else:
        graph_attrs = {
            "rankdir": "LR",
            "bgcolor": "white",
            "pad": "0.3",
        }
        node_attrs = {
            "fontname": "Helvetica",
            "fontsize": "10",
        }
        edge_attrs = {}

    def attr_block(d):
        return ", ".join(f'{k}="{v}"' for k, v in d.items())

    lines = ["digraph {"]
    lines.append(f"  graph [{attr_block(graph_attrs)}];")
    if node_attrs:
        lines.append(f"  node [{attr_block(node_attrs)}];")
    if edge_attrs:
        lines.append(f"  edge [{attr_block(edge_attrs)}];")

    # Stable ids for reproducible files (object id() would change each run).
    uid = {n: f"n{i}" for i, n in enumerate(sorted(nodes, key=lambda v: (v.data, v._op, id(v))))}

    for n in nodes:
        name = uid[n]
        label = "{ data %.4f | grad %.4f }" % (n.data, n.grad)
        # Escape record-label specials; our labels are numeric only.
        lines.append(f'  {name} [label="{label}", shape="record"];')
        if n._op:
            op_name = name + "op"
            # _op is +, *, tanh — no quotes issues
            lines.append(f'  {op_name} [label="{n._op}", shape="ellipse", style="filled"];')
            lines.append(f"  {op_name} -> {name};")

    for n1, n2 in edges:
        if n2._op:
            lines.append(f"  {uid[n1]} -> {uid[n2]}op;")
        else:
            lines.append(f"  {uid[n1]} -> {uid[n2]};")

    lines.append("}")
    return "\n".join(lines) + "\n", nodes, edges


def render(dot_path: Path, fmt: str, dest: Path, extra=None):
    cmd = ["dot", f"-T{fmt}", str(dot_path), "-o", str(dest)]
    if extra:
        cmd[1:1] = extra
    subprocess.check_call(cmd)


def flatten_png(path: Path, background):
    from PIL import Image
    im = Image.open(path).convert("RGBA")
    canvas = Image.new("RGB", im.size, background)
    canvas.paste(im, mask=im.split()[-1])
    canvas.save(path, "PNG", optimize=True)


def main():
    random.seed(0)
    x = [2.0, 3.0, -1.0]
    model = MLP(3, [4, 4, 1])
    raw = model(x)
    root = raw[0] if isinstance(raw, list) else raw
    print("output:", root)

    n_params = 0
    for layer in model.layers:
        for neuron in layer.neurons:
            n_params += len(neuron.w) + 1
    print("parameters:", n_params)

    OUT.mkdir(parents=True, exist_ok=True)
    counts = None
    for theme in ("light", "dark"):
        src, nodes, edges = draw_dot_source(root, theme=theme)
        n_ops = sum(1 for n in nodes if n._op)
        counts = (len(nodes), n_ops, len(edges), n_params)
        print(f"{theme}: Value nodes={len(nodes)} op nodes={n_ops} total drawn={len(nodes)+n_ops} edges={len(edges)}")

        dot_path = OUT / f"dl01-4-mlp-graph-{theme}.dot"
        dot_path.write_text(src)
        svg = OUT / f"dl01-4-mlp-graph-{theme}.svg"
        png = OUT / f"dl01-4-mlp-graph-{theme}.png"
        pdf = OUT / f"dl01-4-mlp-graph-{theme}.pdf"
        render(dot_path, "svg", svg)
        # High enough DPI for lightbox zoom; we may recompress after.
        render(dot_path, "png", png)
        flatten_png(png, (255, 255, 255) if theme == "light" else (0x23, 0x21, 0x36))
        render(dot_path, "pdf", pdf)
        print(" wrote", svg, svg.stat().st_size)
        print(" wrote", png, png.stat().st_size)
        print(" wrote", pdf, pdf.stat().st_size)

    return 0


if __name__ == "__main__":
    sys.exit(main())
