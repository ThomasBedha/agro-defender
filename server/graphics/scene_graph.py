"""Scene graph: node tree with local matrices, depth-first traversal render.

Every object in the game is a Node. A Node stores a local transformation
matrix relative to its parent. World matrix = parent.world * local, so moving
a parent automatically moves all its children.
"""
import cairo


class Node:
    def __init__(self, name=""):
        self.name = name
        self.children = []
        self.matrix = cairo.Matrix()  # local transform
        self.visible = True

    def add(self, child):
        self.children.append(child)
        return child

    def clear(self):
        self.children.clear()

    # --- transform helpers ---
    def reset(self):
        self.matrix = cairo.Matrix()

    def translate(self, tx, ty):
        self.matrix.translate(tx, ty)
        return self

    def rotate(self, angle):
        self.matrix.rotate(angle)
        return self

    def scale(self, sx, sy=None):
        self.matrix.scale(sx, sy if sy is not None else sx)
        return self

    # --- render ---
    def render(self, ctx):
        """Override: draw this node's own shape in local space."""
        pass

    def draw(self, ctx):
        if not self.visible:
            return
        ctx.save()
        ctx.transform(self.matrix)  # M_world = M_parent . M_local
        self.render(ctx)
        for child in self.children:
            child.draw(ctx)
        ctx.restore()


class DrawNode(Node):
    """Node that draws via a callback(ctx). Useful for leaves."""

    def __init__(self, name, draw_fn):
        super().__init__(name)
        self._draw_fn = draw_fn

    def render(self, ctx):
        self._draw_fn(ctx)
