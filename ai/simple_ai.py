import random

from game.board import EMPTY, neighbors, opponent


class SimpleAI:
    def __init__(self, difficulty="Beginner"):
        self.difficulty = difficulty

    def genmove(self, state, color):
        legal = state.legal_moves(color)
        if not legal:
            return "pass"

        ranked = []
        for row, col in legal:
            score = self._move_score(state, row, col, color)
            ranked.append((score, row, col))

        ranked.sort(reverse=True)
        pool_sizes = {
            "Beginner": 40,
            "Easy": 24,
            "Normal": 12,
            "Hard": 6,
            "Expert": 3,
        }
        pool_size = min(pool_sizes.get(self.difficulty, 12), len(ranked))
        score, row, col = random.choice(ranked[:pool_size])
        return row, col

    def _move_score(self, state, row, col, color):
        score = random.random()
        center = (state.size - 1) / 2
        distance = abs(row - center) + abs(col - center)
        score += max(0, 12 - distance) * 0.15

        for nr, nc in neighbors(row, col, state.size):
            if state.grid[nr][nc] == color:
                score += 1.0
            elif state.grid[nr][nc] == opponent(color):
                score += 1.4
            elif state.grid[nr][nc] == EMPTY:
                score += 0.25

        trial = state.copy()
        result = trial.play(row, col, color)
        score += result.captured * 8
        return score
