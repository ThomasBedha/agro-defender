
"""Enemy path definition (grid cells -> pixel polyline)."""

from graphics import layout as L

# Jalur default jika konfigurasi level tidak menyediakan jalur.
DEFAULT_PATH_CELLS = [
    (-1, 1),
    (2, 1),
    (2, 4),
    (5, 4),
    (5, 1),
    (8, 1),
    (8, 5),
    (12, 5),
]


def _all_cells(path_cells=None):
    """Mengambil semua petak yang dilewati jalan."""

    if path_cells is None:
        path_cells = DEFAULT_PATH_CELLS

    cells = [tuple(path_cells[0])]

    for (c1, r1), (c2, r2) in zip(
        path_cells, path_cells[1:]
    ):
        steps = max(abs(c2 - c1), abs(r2 - r1))

        for i in range(1, steps + 1):
            col = c1 + (c2 - c1) * i // steps
            row = r1 + (r2 - r1) * i // steps

            cells.append((col, row))

    return cells


def path_points(path_cells=None):
    """Mengubah koordinat petak menjadi koordinat pixel."""

    return [
        L.cell_center(col, row)
        for col, row in _all_cells(path_cells)
    ]


def path_cell_set(path_cells=None):
    """Mengambil seluruh petak yang tidak boleh dibangun."""

    return {
        (col, row)
        for col, row in _all_cells(path_cells)
        if 0 <= col < L.COLS and 0 <= row < L.ROWS
    }
