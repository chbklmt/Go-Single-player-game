import threading

import pygame

from ai.katago_engine import KataGoEngine
from ai.simple_ai import SimpleAI
from game.board import BLACK, WHITE
from game.game_state import GameState
from .board_view import BoardView
from .theme import (
    ACCENT,
    BG,
    MENU_ACCENT,
    MENU_BG_BOTTOM,
    MENU_BG_TOP,
    MENU_BORDER,
    MENU_PANEL,
    MENU_TEXT,
    MENU_TEXT_SECONDARY,
    MUTED,
    PANEL,
    SUCCESS,
    TEXT,
)
from .widgets import Button


WIDTH = 1100
HEIGHT = 760
DIFFICULTIES = ["Beginner", "Easy", "Normal", "Hard", "Expert"]
DIFFICULTY_LABELS = {
    "Beginner": "\u5165\u95e8",
    "Easy": "\u7b80\u5355",
    "Normal": "\u666e\u901a",
    "Hard": "\u56f0\u96be",
    "Expert": "\u4e13\u5bb6",
}
FONT_PATH = "C:/Windows/Fonts/msyh.ttc"


class GoApp:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("\u56f4\u68cb AI \u5bf9\u6218")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(FONT_PATH, 24)
        self.small_font = pygame.font.Font(FONT_PATH, 18)
        self.large_font = pygame.font.Font(FONT_PATH, 42)
        self.mode = "menu"
        self.running = True
        self.difficulty = "Normal"
        self.human_color = BLACK
        self.state = GameState()
        self.ai = SimpleAI(self.difficulty)
        self.katago = KataGoEngine()
        self.status = "\u8bf7\u9009\u62e9\u5bf9\u5c40\u8bbe\u7f6e\u3002"
        self.ai_pending_since = None
        self.ai_thread = None
        self.ai_result = None
        self.buttons = []
        self.game_buttons = []
        self.board_view = BoardView((30, 30, 700, 700))
        self.menu_step = 1
        self.transition_alpha = 255
        self.transition_start = 0
        self.transition_direction = None
        self.next_step = None
        self.show_count_confirm = False
        self._build_menu_buttons()

    def run(self):
        while self.running:
            mouse_pos = pygame.mouse.get_pos()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif self.mode == "menu":
                    self._handle_menu_event(event)
                elif self.mode == "game":
                    self._handle_game_event(event)

            self.screen.fill(BG)
            if self.mode == "menu":
                self._draw_menu(mouse_pos)
            else:
                self._prepare_ai_turn()
                self._apply_ai_result()
                self._draw_game(mouse_pos)
            pygame.display.flip()
            if self.mode == "game":
                self._maybe_start_ai_worker()
            self.clock.tick(60)

        self.katago.stop()
        pygame.quit()

    def _build_menu_buttons(self):
        pass

    def _draw_menu(self, mouse_pos):
        self._draw_gradient_bg(self.screen)
        alpha = self._update_transition()

        if self.menu_step == 1:
            self._draw_step1_difficulty(mouse_pos, alpha)
        elif self.menu_step == 2:
            self._draw_step2_color(mouse_pos, alpha)
        elif self.menu_step == 3:
            self._draw_step3_confirm(mouse_pos, alpha)

    def _draw_step1_difficulty(self, mouse_pos, alpha):
        panel_rect = pygame.Rect(350, 180, 400, 480)
        self._draw_glass_panel(self.screen, panel_rect, alpha)

        temp_surface = pygame.Surface(panel_rect.size, pygame.SRCALPHA)

        title = self.large_font.render("\u9009\u62e9\u96be\u5ea6", True, MENU_TEXT)
        title.set_alpha(alpha)
        title_rect = title.get_rect(centerx=panel_rect.width // 2, top=40)
        temp_surface.blit(title, title_rect)

        button_y = 120
        for i, name in enumerate(DIFFICULTIES):
            label = DIFFICULTY_LABELS[name]
            is_selected = name == self.difficulty
            btn_rect = pygame.Rect(50, button_y, 300, 56)

            if is_selected:
                btn_surface = pygame.Surface(btn_rect.size, pygame.SRCALPHA)
                color = MENU_ACCENT + (alpha,)
                pygame.draw.rect(btn_surface, color, btn_surface.get_rect(), border_radius=12)
                temp_surface.blit(btn_surface, btn_rect.topleft)
                text_color = (255, 255, 255)
            else:
                btn_surface = pygame.Surface(btn_rect.size, pygame.SRCALPHA)
                color = MENU_PANEL + (int(alpha * 0.5),)
                pygame.draw.rect(btn_surface, color, btn_surface.get_rect(), border_radius=12)
                border_color = MENU_BORDER + (int(alpha * 0.1),)
                pygame.draw.rect(btn_surface, border_color, btn_surface.get_rect(), width=1, border_radius=12)

                global_rect = pygame.Rect(panel_rect.x + btn_rect.x, panel_rect.y + btn_rect.y, btn_rect.width, btn_rect.height)
                if global_rect.collidepoint(mouse_pos):
                    overlay = (255, 255, 255, int(alpha * 0.1))
                    pygame.draw.rect(btn_surface, overlay, btn_surface.get_rect(), border_radius=12)

                temp_surface.blit(btn_surface, btn_rect.topleft)
                text_color = MENU_TEXT

            btn_label = self.font.render(label, True, text_color)
            btn_label.set_alpha(alpha)
            btn_label_rect = btn_label.get_rect(center=btn_rect.center)
            temp_surface.blit(btn_label, btn_label_rect)

            button_y += 68

        self.screen.blit(temp_surface, panel_rect.topleft)

    def _draw_step2_color(self, mouse_pos, alpha):
        panel_rect = pygame.Rect(350, 240, 400, 320)
        self._draw_glass_panel(self.screen, panel_rect, alpha)

        temp_surface = pygame.Surface(panel_rect.size, pygame.SRCALPHA)

        title = self.large_font.render("选择执棋", True, MENU_TEXT)
        title.set_alpha(alpha)
        title_rect = title.get_rect(centerx=panel_rect.width // 2, top=40)
        temp_surface.blit(title, title_rect)

        button_y = 120
        for color_choice, label in [(BLACK, "执黑先行"), (WHITE, "执白后行")]:
            is_selected = color_choice == self.human_color
            btn_rect = pygame.Rect(50, button_y, 300, 64)

            if is_selected:
                btn_surface = pygame.Surface(btn_rect.size, pygame.SRCALPHA)
                color = MENU_ACCENT + (alpha,)
                pygame.draw.rect(btn_surface, color, btn_surface.get_rect(), border_radius=12)
                temp_surface.blit(btn_surface, btn_rect.topleft)
                text_color = (255, 255, 255)
            else:
                btn_surface = pygame.Surface(btn_rect.size, pygame.SRCALPHA)
                color = MENU_PANEL + (int(alpha * 0.5),)
                pygame.draw.rect(btn_surface, color, btn_surface.get_rect(), border_radius=12)
                border_color = MENU_BORDER + (int(alpha * 0.1),)
                pygame.draw.rect(btn_surface, border_color, btn_surface.get_rect(), width=1, border_radius=12)

                global_rect = pygame.Rect(panel_rect.x + btn_rect.x, panel_rect.y + btn_rect.y, btn_rect.width, btn_rect.height)
                if global_rect.collidepoint(mouse_pos):
                    overlay = (255, 255, 255, int(alpha * 0.1))
                    pygame.draw.rect(btn_surface, overlay, btn_surface.get_rect(), border_radius=12)

                temp_surface.blit(btn_surface, btn_rect.topleft)
                text_color = MENU_TEXT

            btn_label = self.font.render(label, True, text_color)
            btn_label.set_alpha(alpha)
            btn_label_rect = btn_label.get_rect(center=btn_rect.center)
            temp_surface.blit(btn_label, btn_label_rect)

            button_y += 76

        self.screen.blit(temp_surface, panel_rect.topleft)

    def _draw_step3_confirm(self, mouse_pos, alpha):
        panel_rect = pygame.Rect(350, 200, 400, 400)
        self._draw_glass_panel(self.screen, panel_rect, alpha)

        temp_surface = pygame.Surface(panel_rect.size, pygame.SRCALPHA)

        title = self.large_font.render("准备开始", True, MENU_TEXT)
        title.set_alpha(alpha)
        title_rect = title.get_rect(centerx=panel_rect.width // 2, top=40)
        temp_surface.blit(title, title_rect)

        summary_y = 120
        difficulty_text = f"难度：{DIFFICULTY_LABELS[self.difficulty]}"
        difficulty_label = self.font.render(difficulty_text, True, MENU_TEXT_SECONDARY)
        difficulty_label.set_alpha(alpha)
        temp_surface.blit(difficulty_label, difficulty_label.get_rect(centerx=panel_rect.width // 2, top=summary_y))

        color_text = f"执棋：{'黑方先行' if self.human_color == BLACK else '白方后行'}"
        color_label = self.font.render(color_text, True, MENU_TEXT_SECONDARY)
        color_label.set_alpha(alpha)
        temp_surface.blit(color_label, color_label.get_rect(centerx=panel_rect.width // 2, top=summary_y + 35))

        start_btn_rect = pygame.Rect(50, 220, 300, 72)
        start_btn_surface = pygame.Surface(start_btn_rect.size, pygame.SRCALPHA)
        btn_color = MENU_ACCENT
        global_start_rect = pygame.Rect(panel_rect.x + start_btn_rect.x, panel_rect.y + start_btn_rect.y, start_btn_rect.width, start_btn_rect.height)
        if global_start_rect.collidepoint(mouse_pos):
            btn_color = tuple(min(255, c + 15) for c in btn_color)
        btn_color_alpha = btn_color + (alpha,)
        pygame.draw.rect(start_btn_surface, btn_color_alpha, start_btn_surface.get_rect(), border_radius=12)
        temp_surface.blit(start_btn_surface, start_btn_rect.topleft)

        start_label = self.font.render("开始对局", True, (255, 255, 255))
        start_label.set_alpha(alpha)
        temp_surface.blit(start_label, start_label.get_rect(center=start_btn_rect.center))

        back_text = self.small_font.render("返回修改", True, MENU_TEXT_SECONDARY)
        back_text.set_alpha(alpha)
        temp_surface.blit(back_text, back_text.get_rect(centerx=panel_rect.width // 2, top=330))

        self.screen.blit(temp_surface, panel_rect.topleft)

    def _draw_game(self, mouse_pos):
        hover = self.board_view.board_point_from_mouse(mouse_pos)
        self.board_view.draw(self.screen, self.state.grid, hover, self._last_stone_move())
        panel = pygame.Rect(760, 30, 310, 700)
        pygame.draw.rect(self.screen, PANEL, panel, border_radius=8)

        y = 60
        self._panel_text("\u56f4\u68cb AI \u5bf9\u6218", 790, y, self.font, TEXT)
        y += 50
        self._panel_text(f"\u96be\u5ea6\uff1a{DIFFICULTY_LABELS[self.difficulty]}", 790, y)
        y += 32
        self._panel_text(f"\u4f60\u6267\uff1a{self._color_label(self.human_color)}", 790, y)
        y += 32
        engine = "KataGo" if self.katago.available else "\u5185\u7f6e AI"
        self._panel_text(f"\u5f15\u64ce\uff1a{engine}", 790, y)
        y += 52
        turn = "\u68cb\u5c40\u7ed3\u675f" if self.state.game_over else f"\u8f6e\u5230\uff1a{self._color_label(self.state.current_player)}"
        self._panel_text(turn, 790, y, self.font, ACCENT)
        y += 45

        status_lines = self._wrap_text(self.state.result_message or self.status, 260)
        for line in status_lines:
            self._panel_text(line, 790, y, self.small_font, MUTED)
            y += 25

        for button in self.game_buttons:
            button.draw(self.screen, self.font, mouse_pos)

        if self.show_count_confirm:
            self._draw_count_confirm_dialog(mouse_pos)

    def _handle_game_event(self, event):
        if self.show_count_confirm:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                dialog_rect = pygame.Rect(300, 250, 500, 260)
                confirm_btn_rect = pygame.Rect(dialog_rect.x + 50, dialog_rect.y + 160, 180, 56)
                cancel_btn_rect = pygame.Rect(dialog_rect.x + 270, dialog_rect.y + 160, 180, 56)

                if confirm_btn_rect.collidepoint(event.pos):
                    self._confirm_count()
                    return
                elif cancel_btn_rect.collidepoint(event.pos):
                    self._cancel_count()
                    return
            return

        for button in self.game_buttons:
            if button.handle_event(event):
                return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.state.game_over or self.state.current_player != self.human_color:
                return
            point = self.board_view.board_point_from_mouse(event.pos)
            if point:
                result = self.state.play(*point, self.human_color)
                self.status = "\u4f60\u5df2\u843d\u5b50\u3002" if result.ok else result.message

    def _handle_menu_event(self, event):
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return
        if self.transition_direction is not None:
            return

        mouse_pos = event.pos

        if self.menu_step == 1:
            panel_rect = pygame.Rect(350, 180, 400, 480)
            button_y = 120
            for name in DIFFICULTIES:
                btn_rect = pygame.Rect(panel_rect.x + 50, panel_rect.y + button_y, 300, 56)
                if btn_rect.collidepoint(mouse_pos):
                    self.difficulty = name
                    self._start_transition("out", next_step=2)
                    return
                button_y += 68

        elif self.menu_step == 2:
            panel_rect = pygame.Rect(350, 240, 400, 320)
            button_y = 120
            for color_choice, label in [(BLACK, "\u6267\u9ed1\u5148\u884c"), (WHITE, "\u6267\u767d\u540e\u884c")]:
                btn_rect = pygame.Rect(panel_rect.x + 50, panel_rect.y + button_y, 300, 64)
                if btn_rect.collidepoint(mouse_pos):
                    self.human_color = color_choice
                    self._start_transition("out", next_step=3)
                    return
                button_y += 76

        elif self.menu_step == 3:
            panel_rect = pygame.Rect(350, 200, 400, 400)
            start_btn_rect = pygame.Rect(panel_rect.x + 50, panel_rect.y + 220, 300, 72)
            if start_btn_rect.collidepoint(mouse_pos):
                self._start_game()
                return

            back_rect = pygame.Rect(panel_rect.x + 50, panel_rect.y + 320, 300, 40)
            if back_rect.collidepoint(mouse_pos):
                self.menu_step = 1
                self.transition_alpha = 255
                self.transition_direction = None
                return

    def _prepare_ai_turn(self):
        if self._is_ai_turn() and self.ai_pending_since is None and self.ai_thread is None:
            self.ai_pending_since = pygame.time.get_ticks()
            self.status = "AI \u601d\u8003\u4e2d..."

    def _maybe_start_ai_worker(self):
        if not self._is_ai_turn():
            self.ai_pending_since = None
            self.ai_thread = None
            self.ai_result = None
            return
        if self.ai_thread is not None or self.ai_pending_since is None:
            return
        if pygame.time.get_ticks() - self.ai_pending_since < 250:
            return

        job_state = self.state
        color = self.state.current_player
        self.ai_thread = threading.Thread(target=self._calculate_ai_move, args=(job_state, color), daemon=True)
        self.ai_thread.start()

    def _calculate_ai_move(self, job_state, color):
        move = self.katago.genmove(job_state, color) if self.katago.available else None
        if move is None:
            move = self.ai.genmove(job_state, color)
        self.ai_result = (job_state, move)

    def _apply_ai_result(self):
        if self.ai_result is None:
            return
        job_state, move = self.ai_result
        self.ai_result = None
        self.ai_thread = None
        self.ai_pending_since = None
        if job_state is not self.state or not self._is_ai_turn():
            return

        if move == "pass":
            self.state.pass_turn()
            self.status = "AI \u9009\u62e9\u505c\u4e00\u624b\u3002"
        elif move == "resign":
            self.state.resign()
            self.status = "AI \u8ba4\u8f93\u3002"
        else:
            result = self.state.play(*move)
            self.status = "AI \u5df2\u843d\u5b50\u3002" if result.ok else f"AI \u843d\u5b50\u5931\u8d25\uff1a{result.message}"

    def _is_ai_turn(self):
        return self.mode == "game" and not self.state.game_over and self.state.current_player != self.human_color

    def _start_game(self):
        self.state = GameState()
        self.ai = SimpleAI(self.difficulty)
        self.mode = "game"
        self._build_game_buttons()
        self.ai_pending_since = None
        self.ai_thread = None
        self.ai_result = None
        self.status = "\u5bf9\u5c40\u5f00\u59cb\u3002"
        if self.human_color == WHITE:
            self.status = "AI \u5148\u884c\u3002"

    def _to_menu(self):
        self.mode = "menu"
        self.ai_pending_since = None
        self.ai_result = None
        self.menu_step = 1
        self.transition_alpha = 255
        self.transition_direction = None
        self._build_menu_buttons()

    def _set_difficulty(self, value):
        pass

    def _set_color(self, color):
        pass

    def _build_game_buttons(self):
        self.game_buttons = [
            Button((790, 476, 120, 44), "\u505c\u4e00\u624b", self._pass_turn),
            Button((925, 476, 120, 44), "\u8ba4\u8f93", self._resign, "danger"),
            Button((790, 532, 255, 44), "\u7ed3\u675f\u6570\u5b50", self._count_territory),
            Button((790, 588, 255, 44), "\u91cd\u65b0\u5f00\u59cb", self._start_game),
            Button((790, 644, 255, 44), "\u8fd4\u56de\u83dc\u5355", self._to_menu, "muted"),
        ]

    def _pass_turn(self):
        if not self.state.game_over and self.state.current_player == self.human_color:
            self.state.pass_turn(self.human_color)
            self.status = "\u4f60\u9009\u62e9\u505c\u4e00\u624b\u3002"

    def _resign(self):
        if not self.state.game_over:
            self.state.resign(self.human_color)
            self.status = "\u4f60\u5df2\u8ba4\u8f93\u3002"

    def _count_territory(self):
        if not self.state.game_over:
            self.show_count_confirm = True

    def _confirm_count(self):
        if not self.state.game_over:
            self.state.finish_by_area_estimate()
            self.status = "\u7ec8\u5c40\u6570\u5b50\u5b8c\u6210\u3002"
        self.show_count_confirm = False

    def _cancel_count(self):
        self.show_count_confirm = False
        self.status = "\u7ee7\u7eed\u5bf9\u5f08\u3002"

    def _draw_count_confirm_dialog(self, mouse_pos):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0, 0))

        dialog_rect = pygame.Rect(300, 250, 500, 260)
        self._draw_glass_panel(self.screen, dialog_rect, 255)

        temp_surface = pygame.Surface(dialog_rect.size, pygame.SRCALPHA)

        title = self.large_font.render("\u786e\u8ba4\u7ed3\u675f\u5bf9\u5c40\uff1f", True, MENU_TEXT)
        temp_surface.blit(title, title.get_rect(centerx=dialog_rect.width // 2, top=40))

        message = self.font.render("\u5c06\u7acb\u5373\u6570\u5b50\u5224\u5b9a\u80dc\u8d1f", True, MENU_TEXT_SECONDARY)
        temp_surface.blit(message, message.get_rect(centerx=dialog_rect.width // 2, top=100))

        confirm_btn_rect = pygame.Rect(50, 160, 180, 56)
        confirm_btn_surface = pygame.Surface(confirm_btn_rect.size, pygame.SRCALPHA)
        btn_color = MENU_ACCENT
        global_confirm_rect = pygame.Rect(dialog_rect.x + confirm_btn_rect.x, dialog_rect.y + confirm_btn_rect.y, confirm_btn_rect.width, confirm_btn_rect.height)
        if global_confirm_rect.collidepoint(mouse_pos):
            btn_color = tuple(min(255, c + 15) for c in btn_color)
        pygame.draw.rect(confirm_btn_surface, btn_color, confirm_btn_surface.get_rect(), border_radius=12)
        temp_surface.blit(confirm_btn_surface, confirm_btn_rect.topleft)
        confirm_label = self.font.render("\u786e\u8ba4\u7ed3\u675f", True, (255, 255, 255))
        temp_surface.blit(confirm_label, confirm_label.get_rect(center=confirm_btn_rect.center))

        cancel_btn_rect = pygame.Rect(270, 160, 180, 56)
        cancel_btn_surface = pygame.Surface(cancel_btn_rect.size, pygame.SRCALPHA)
        cancel_color = MENU_PANEL
        global_cancel_rect = pygame.Rect(dialog_rect.x + cancel_btn_rect.x, dialog_rect.y + cancel_btn_rect.y, cancel_btn_rect.width, cancel_btn_rect.height)
        if global_cancel_rect.collidepoint(mouse_pos):
            cancel_color = tuple(min(255, c + 20) for c in cancel_color)
        cancel_color_alpha = cancel_color + (128,)
        pygame.draw.rect(cancel_btn_surface, cancel_color_alpha, cancel_btn_surface.get_rect(), border_radius=12)
        border_color = MENU_BORDER + (25,)
        pygame.draw.rect(cancel_btn_surface, border_color, cancel_btn_surface.get_rect(), width=1, border_radius=12)
        temp_surface.blit(cancel_btn_surface, cancel_btn_rect.topleft)
        cancel_label = self.font.render("\u7ee7\u7eed\u5bf9\u5f08", True, MENU_TEXT)
        temp_surface.blit(cancel_label, cancel_label.get_rect(center=cancel_btn_rect.center))

        self.screen.blit(temp_surface, dialog_rect.topleft)

    def _color_label(self, color):
        return "\u9ed1\u65b9" if color == BLACK else "\u767d\u65b9"

    def _last_stone_move(self):
        for move in reversed(self.state.move_history):
            if isinstance(move, tuple):
                return move
        return None

    def _panel_text(self, text, x, y, font=None, color=TEXT):
        rendered = (font or self.small_font).render(text, True, color)
        self.screen.blit(rendered, (x, y))

    def _wrap_text(self, text, width):
        lines = []
        line = ""
        for char in text:
            trial = line + char
            if self.small_font.size(trial)[0] <= width:
                line = trial
            else:
                if line:
                    lines.append(line)
                line = char
        if line:
            lines.append(line)
        return lines or [""]

    def _draw_gradient_bg(self, surface):
        for y in range(HEIGHT):
            ratio = y / HEIGHT
            color = tuple(
                int(MENU_BG_TOP[i] + (MENU_BG_BOTTOM[i] - MENU_BG_TOP[i]) * ratio)
                for i in range(3)
            )
            pygame.draw.line(surface, color, (0, y), (WIDTH, y))

    def _draw_glass_panel(self, surface, rect, alpha):
        temp_surface = pygame.Surface(rect.size, pygame.SRCALPHA)
        panel_color = MENU_PANEL + (int(alpha * 0.7),)
        pygame.draw.rect(temp_surface, panel_color, temp_surface.get_rect(), border_radius=16)

        shadow_surface = pygame.Surface((rect.width + 48, rect.height + 48), pygame.SRCALPHA)
        shadow_color = (0, 0, 0, int(alpha * 0.08))
        pygame.draw.rect(shadow_surface, shadow_color, (0, 8, rect.width + 48, rect.height + 48), border_radius=16)
        surface.blit(shadow_surface, (rect.x - 24, rect.y - 24))

        surface.blit(temp_surface, rect.topleft)

        border_color = (255, 255, 255, int(alpha * 0.3))
        border_surface = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(border_surface, border_color, border_surface.get_rect(), width=1, border_radius=16)
        surface.blit(border_surface, rect.topleft)

    def _update_transition(self):
        if self.transition_direction is None:
            return self.transition_alpha

        elapsed = pygame.time.get_ticks() - self.transition_start
        progress = min(1.0, elapsed / 300)

        if self.transition_direction == "out":
            self.transition_alpha = int(255 * (1 - progress))
            if progress >= 1.0:
                self.menu_step = self.next_step
                self._start_transition("in")
        elif self.transition_direction == "in":
            self.transition_alpha = int(255 * progress)
            if progress >= 1.0:
                self.transition_direction = None

        return self.transition_alpha

    def _start_transition(self, direction, next_step=None):
        self.transition_direction = direction
        self.transition_start = pygame.time.get_ticks()
        if next_step is not None:
            self.next_step = next_step
