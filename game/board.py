EMPTY = 0
BLACK = 1
WHITE = 2

BOARD_SIZE = 19


def opponent(color):
    return WHITE if color == BLACK else BLACK


def color_name(color):
    return "Black" if color == BLACK else "White"


def gtp_color(color):
    return "B" if color == BLACK else "W"


def in_bounds(row, col, size=BOARD_SIZE):
    return 0 <= row < size and 0 <= col < size


def neighbors(row, col, size=BOARD_SIZE):
    if row > 0:
        yield row - 1, col
    if row < size - 1:
        yield row + 1, col
    if col > 0:
        yield row, col - 1
    if col < size - 1:
        yield row, col + 1


def copy_grid(grid):
    return [row[:] for row in grid]


def empty_grid(size=BOARD_SIZE):
    return [[EMPTY for _ in range(size)] for _ in range(size)]


def board_hash(grid):
    return tuple(tuple(row) for row in grid)


def to_gtp_coord(row, col, size=BOARD_SIZE):
    letters = "ABCDEFGHJKLMNOPQRST"
    return f"{letters[col]}{size - row}"


def from_gtp_coord(value, size=BOARD_SIZE):
    value = value.strip().upper()
    if value in {"PASS", "RESIGN"}:
        return value.lower()
    letters = "ABCDEFGHJKLMNOPQRST"
    col = letters.index(value[0])
    row = size - int(value[1:])
    return row, col
