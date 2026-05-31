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

        # 不同难度使用不同的选择策略
        if self.difficulty == "Expert":
            # 专家：直接选最佳
            score, row, col = ranked[0]
        elif self.difficulty == "Hard":
            # 困难：80%选最佳，20%从前3选
            if random.random() < 0.8:
                score, row, col = ranked[0]
            else:
                score, row, col = random.choice(ranked[:min(3, len(ranked))])
        else:
            # 其他难度：从候选池随机选
            score, row, col = random.choice(ranked[:pool_size])

        return row, col

    def _move_score(self, state, row, col, color):
        # 不同难度使用不同的随机性强度
        randomness = {
            "Beginner": 0.8,   # 入门：随机性很大
            "Easy": 0.5,       # 简单：随机性较大
            "Normal": 0.2,     # 普通：随机性中等
            "Hard": 0.1,       # 困难：随机性较小
            "Expert": 0.05,    # 专家：随机性很小
        }
        score = random.random() * randomness.get(self.difficulty, 0.2)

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
