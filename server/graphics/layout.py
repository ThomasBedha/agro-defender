"""Screen layout constants and hit-test helpers."""
W = 960
H = 540

TOP = 48              # top info bar
GRID_Y = 48
CELL = 60
COLS = 12
ROWS = 7
FIELD_W = CELL * COLS      # 720
FIELD_H = CELL * ROWS      # 420

PANEL_X = FIELD_W          # 720
PANEL_W = W - FIELD_W      # 240
PANEL_Y = TOP
PANEL_H = FIELD_H

BOTTOM_Y = GRID_Y + FIELD_H   # 468
BOTTOM_H = H - BOTTOM_Y       # 72

# tower panel cards
CARD_X = PANEL_X + 12
CARD_W = PANEL_W - 24
CARD_H = 104
CARD_GAP = 8
CARD_Y0 = PANEL_Y + 12

# menu
MENU_BTN = (380, 372, 200, 46)

# peta level: posisi bunderan level (x, y) + jari-jari
LEVEL_RADIUS = 38
LEVEL_SPOTS = [(210, 384), (480, 268), (750, 352)]
LEVEL_COMING_SOON = (825, 210)
LEVEL_BACK = (24, 480, 120, 36)


def cell_center(col, row):
    return (col * CELL + CELL / 2, GRID_Y + row * CELL + CELL / 2)


def cell_at(x, y):
    if x < 0 or x >= FIELD_W or y < GRID_Y or y >= BOTTOM_Y:
        return None
    return (int(x // CELL), int((y - GRID_Y) // CELL))


def tower_card_rect(i):
    return (CARD_X, CARD_Y0 + i * (CARD_H + CARD_GAP), CARD_W, CARD_H)


def tower_card_index(x, y):
    for i in range(3):
        rx, ry, rw, rh = tower_card_rect(i)
        if rx <= x <= rx + rw and ry <= y <= ry + rh:
            return i
    return None


def buildable_cells(path_cells=None):
    """Every grid cell except the road, so towers can be built anywhere."""
    from engine.path import path_cell_set
    roads = path_cell_set(path_cells)
    return {
        (col, row)
        for col in range(COLS)
        for row in range(ROWS)
        if (col, row) not in roads
    }


def in_rect(rect, x, y):
    rx, ry, rw, rh = rect
    return rx <= x <= rx + rw and ry <= y <= ry + rh


def level_circle_at(x, y):
    for i, (cx, cy) in enumerate(LEVEL_SPOTS):
        if (x - cx) ** 2 + (y - cy) ** 2 <= LEVEL_RADIUS ** 2:
            return i
    return None
