from dataclasses import dataclass, field

from .board import (
    BLACK,
    BOARD_SIZE,
    EMPTY,
    WHITE,
    board_hash,
    copy_grid,
    empty_grid,
    in_bounds,
    neighbors,
    opponent,
)


@dataclass
class MoveResult:
    ok: bool
    message: str = ""
    captured: int = 0


@dataclass
class GameState:
    size: int = BOARD_SIZE
    komi: float = 7.5
    grid: list[list[int]] = field(default_factory=empty_grid)
    current_player: int = BLACK
    passes: int = 0
    game_over: bool = False
    winner: int | None = None
    result_message: str = ""
    move_history: list[tuple[int, int, int] | str] = field(default_factory=list)
    position_history: set[tuple[tuple[int, ...], ...]] = field(default_factory=set)

    def __post_init__(self):
        self.position_history.add(board_hash(self.grid))

    def reset(self):
        self.grid = empty_grid(self.size)
        self.current_player = BLACK
        self.passes = 0
        self.game_over = False
        self.winner = None
        self.result_message = ""
        self.move_history.clear()
        self.position_history = {board_hash(self.grid)}

    def copy(self):
        state = GameState(size=self.size, komi=self.komi)
        state.grid = copy_grid(self.grid)
        state.current_player = self.current_player
        state.passes = self.passes
        state.game_over = self.game_over
        state.winner = self.winner
        state.result_message = self.result_message
        state.move_history = self.move_history[:]
        state.position_history = set(self.position_history)
        return state

    def play(self, row, col, color=None):
        if self.game_over:
            return MoveResult(False, "\u68cb\u5c40\u5df2\u7ecf\u7ed3\u675f\u3002")
        color = color or self.current_player
        if not in_bounds(row, col, self.size):
            return MoveResult(False, "\u843d\u70b9\u8d85\u51fa\u68cb\u76d8\u3002")
        if self.grid[row][col] != EMPTY:
            return MoveResult(False, "\u8fd9\u91cc\u5df2\u7ecf\u6709\u68cb\u5b50\u3002")

        next_grid = copy_grid(self.grid)
        next_grid[row][col] = color
        captured = 0

        for nr, nc in neighbors(row, col, self.size):
            if next_grid[nr][nc] == opponent(color):
                group = self._collect_group(next_grid, nr, nc)
                if not self._has_liberty(next_grid, group):
                    captured += len(group)
                    for gr, gc in group:
                        next_grid[gr][gc] = EMPTY

        own_group = self._collect_group(next_grid, row, col)
        if not self._has_liberty(next_grid, own_group):
            return MoveResult(False, "\u4e0d\u80fd\u4e0b\u7981\u5165\u70b9\u3002")

        next_hash = board_hash(next_grid)
        if next_hash in self.position_history:
            return MoveResult(False, "\u4e0d\u80fd\u91cd\u590d\u4e4b\u524d\u7684\u5c40\u9762\u3002")

        self.grid = next_grid
        self.position_history.add(next_hash)
        self.move_history.append((color, row, col))
        self.passes = 0
        self.current_player = opponent(color)
        return MoveResult(True, captured=captured)

    def pass_turn(self, color=None):
        if self.game_over:
            return
        color = color or self.current_player
        self.move_history.append("pass")
        self.passes += 1
        if self.passes >= 2:
            self.finish_by_area_estimate()
            return
        self.current_player = opponent(color)

    def resign(self, color=None):
        color = color or self.current_player
        self.game_over = True
        self.winner = opponent(color)
        self.result_message = "\u9ed1\u65b9\u4e2d\u76d8\u80dc\u3002" if self.winner == BLACK else "\u767d\u65b9\u4e2d\u76d8\u80dc\u3002"

    def legal_moves(self, color=None):
        color = color or self.current_player
        moves = []
        for row in range(self.size):
            for col in range(self.size):
                trial = self.copy()
                if trial.play(row, col, color).ok:
                    moves.append((row, col))
        return moves

    def finish_by_area_estimate(self):
        black_score = 0
        white_score = self.komi
        visited = set()

        for row in range(self.size):
            for col in range(self.size):
                stone = self.grid[row][col]
                if stone == BLACK:
                    black_score += 1
                elif stone == WHITE:
                    white_score += 1
                elif (row, col) not in visited:
                    region, borders = self._empty_region(row, col, visited)
                    if borders == {BLACK}:
                        black_score += len(region)
                    elif borders == {WHITE}:
                        white_score += len(region)

        self.game_over = True
        self.winner = BLACK if black_score > white_score else WHITE
        diff = abs(black_score - white_score)
        side = "\u9ed1\u65b9" if self.winner == BLACK else "\u767d\u65b9"
        self.result_message = f"{side}\u80dc {diff:.1f} \u76ee\u3002"

    def _collect_group(self, grid, row, col):
        color = grid[row][col]
        stack = [(row, col)]
        group = set()
        while stack:
            point = stack.pop()
            if point in group:
                continue
            group.add(point)
            for nr, nc in neighbors(*point, self.size):
                if grid[nr][nc] == color and (nr, nc) not in group:
                    stack.append((nr, nc))
        return group

    def _has_liberty(self, grid, group):
        for row, col in group:
            for nr, nc in neighbors(row, col, self.size):
                if grid[nr][nc] == EMPTY:
                    return True
        return False

    def _empty_region(self, row, col, visited):
        stack = [(row, col)]
        region = set()
        borders = set()
        while stack:
            point = stack.pop()
            if point in region:
                continue
            region.add(point)
            visited.add(point)
            for nr, nc in neighbors(*point, self.size):
                value = self.grid[nr][nc]
                if value == EMPTY and (nr, nc) not in region:
                    stack.append((nr, nc))
                elif value in {BLACK, WHITE}:
                    borders.add(value)
        return region, borders
