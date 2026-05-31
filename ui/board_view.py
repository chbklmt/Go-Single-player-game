import pygame

from game.board import BLACK, BOARD_SIZE, EMPTY, WHITE
from .theme import BOARD_BG, BOARD_LINE, BLACK_STONE, WHITE_STONE, WHITE_STONE_EDGE


class BoardView:
    def __init__(self, rect, size=BOARD_SIZE):
        self.rect = pygame.Rect(rect)
        self.size = size
        self.margin = 28
        self.cell = (self.rect.width - self.margin * 2) / (size - 1)

    def draw(self, surface, grid, hover=None, last_move=None):
        pygame.draw.rect(surface, BOARD_BG, self.rect, border_radius=4)
        for index in range(self.size):
            start = self._point(index, 0)
            end = self._point(index, self.size - 1)
            pygame.draw.line(surface, BOARD_LINE, start, end, 2)
            start = self._point(0, index)
            end = self._point(self.size - 1, index)
            pygame.draw.line(surface, BOARD_LINE, start, end, 2)

        for point in [3, 9, 15]:
            for other in [3, 9, 15]:
                pygame.draw.circle(surface, BOARD_LINE, self._point(point, other), 5)

        if hover and grid[hover[0]][hover[1]] == EMPTY:
            pygame.draw.circle(surface, (40, 40, 40), self._point(*hover), 12, 2)

        radius = int(self.cell * 0.42)
        for row in range(self.size):
            for col in range(self.size):
                value = grid[row][col]
                if value == EMPTY:
                    continue
                center = self._point(row, col)
                if value == BLACK:
                    pygame.draw.circle(surface, BLACK_STONE, center, radius)
                elif value == WHITE:
                    pygame.draw.circle(surface, WHITE_STONE, center, radius)
                    pygame.draw.circle(surface, WHITE_STONE_EDGE, center, radius, 2)

        if last_move:
            color, row, col = last_move
            marker = (245, 245, 245) if color == BLACK else (25, 25, 25)
            center = self._point(row, col)
            pygame.draw.circle(surface, marker, center, max(5, radius // 3), 2)
            pygame.draw.line(surface, marker, (center[0] - 6, center[1]), (center[0] + 6, center[1]), 2)
            pygame.draw.line(surface, marker, (center[0], center[1] - 6), (center[0], center[1] + 6), 2)

    def board_point_from_mouse(self, pos):
        x, y = pos
        if not self.rect.collidepoint(pos):
            return None
        col = round((x - self.rect.left - self.margin) / self.cell)
        row = round((y - self.rect.top - self.margin) / self.cell)
        if 0 <= row < self.size and 0 <= col < self.size:
            px, py = self._point(row, col)
            if abs(px - x) <= self.cell * 0.45 and abs(py - y) <= self.cell * 0.45:
                return row, col
        return None

    def _point(self, row, col):
        x = self.rect.left + self.margin + col * self.cell
        y = self.rect.top + self.margin + row * self.cell
        return round(x), round(y)
