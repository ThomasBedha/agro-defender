"""Enemy path definition (grid cells -> pixel polyline)."""
from graphics import layout as L

# Path in (col, row). Starts/ends just off-screen so pests walk in/out.
PATH_CELLS = [
    (-1, 1), (2, 1), (2, 4), (5, 4), (5, 1), (8, 1), (8, 5), (12, 5),
]


def path_points():
    pts = []
    for col, row in PATH_CELLS:
        x, y = L.cell_center(col, row)
        pts.append((x, y))
    return pts


def path_cell_set():
    """Cells occupied by the road (not buildable)."""
    cells = set()
    for col, row in PATH_CELLS:
        col = max(0, min(L.COLS - 1, col))
        row = max(0, min(L.ROWS - 1, row))
        cells.add((col, row))
    return cells
