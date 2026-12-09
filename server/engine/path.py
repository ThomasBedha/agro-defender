"""Enemy path definition (grid cells -> pixel polyline)."""
from graphics import layout as L

# Path in (col, row). Starts/ends just off-screen so pests walk in/out.
PATH_CELLS = [
    (-1, 1), (2, 1), (2, 4), (5, 4), (5, 1), (8, 1), (8, 5), (12, 5),
]


def _all_cells():
    """Semua petak yang dilewati jalan, termasuk yang di antara dua belokan."""
    cells = [PATH_CELLS[0]]
    for (c1, r1), (c2, r2) in zip(PATH_CELLS, PATH_CELLS[1:]):
        steps = max(abs(c2 - c1), abs(r2 - r1))
        for i in range(1, steps + 1):
            cells.append((c1 + (c2 - c1) * i // steps, r1 + (r2 - r1) * i // steps))
    return cells


def path_points():
    return [L.cell_center(col, row) for col, row in _all_cells()]


def path_cell_set():
    """Cells occupied by the road (not buildable)."""
    return {(col, row) for col, row in _all_cells()
            if 0 <= col < L.COLS and 0 <= row < L.ROWS}
