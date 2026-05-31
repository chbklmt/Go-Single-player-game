import subprocess
from pathlib import Path

from game.board import BLACK, from_gtp_coord, gtp_color, to_gtp_coord


class KataGoEngine:
    def __init__(self, root=None):
        root = Path(root or "engines/katago")
        self.exe_path = root / "katago.exe"
        self.model_path = root / "model.bin.gz"
        self.config_path = root / "config.cfg"
        self.process = None

    @property
    def available(self):
        return self.exe_path.exists() and self.model_path.exists() and self.config_path.exists()

    def start(self):
        if not self.available:
            return False
        if self.process:
            return True
        self.process = subprocess.Popen(
            [
                str(self.exe_path),
                "gtp",
                "-model",
                str(self.model_path),
                "-config",
                str(self.config_path),
            ],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            bufsize=1,
        )
        self.command("boardsize 19")
        self.command("komi 7.5")
        self.command("clear_board")
        return True

    def sync_from_state(self, state):
        if not self.start():
            return False
        self.command("clear_board")
        for move in state.move_history:
            if move == "pass":
                continue
            color, row, col = move
            self.command(f"play {gtp_color(color)} {to_gtp_coord(row, col, state.size)}")
        return True

    def genmove(self, state, color):
        if not self.sync_from_state(state):
            return None
        response = self.command(f"genmove {gtp_color(color)}")
        if not response:
            return None
        move = response.splitlines()[-1].strip()
        if move.startswith("="):
            move = move[1:].strip()
        return from_gtp_coord(move, state.size)

    def command(self, command):
        if not self.process or not self.process.stdin or not self.process.stdout:
            return ""
        self.process.stdin.write(command + "\n")
        self.process.stdin.flush()
        lines = []
        while True:
            line = self.process.stdout.readline()
            if line == "\n" or line == "":
                break
            lines.append(line.rstrip())
        return "\n".join(lines)

    def stop(self):
        if self.process:
            try:
                self.command("quit")
            finally:
                self.process = None
