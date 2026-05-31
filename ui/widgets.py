import pygame

from .theme import ACCENT, DANGER, MENU_ACCENT, MENU_BORDER, MENU_PANEL, MENU_TEXT, MUTED, PANEL, TEXT


class Button:
    def __init__(self, rect, label, action, variant="default", alpha=255):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.action = action
        self.variant = variant
        self.alpha = alpha

    def draw(self, surface, font, mouse_pos):
        hover = self.rect.collidepoint(mouse_pos)

        if self.variant == "glass":
            base_color = MENU_PANEL
            alpha = int(self.alpha * 0.5)
            color = base_color + (alpha,)
            temp_surface = pygame.Surface(self.rect.size, pygame.SRCALPHA)
            pygame.draw.rect(temp_surface, color, temp_surface.get_rect(), border_radius=12)
            border_color = MENU_BORDER + (int(self.alpha * 0.1),)
            pygame.draw.rect(temp_surface, border_color, temp_surface.get_rect(), width=1, border_radius=12)
            if hover:
                overlay = (255, 255, 255, int(self.alpha * 0.1))
                pygame.draw.rect(temp_surface, overlay, temp_surface.get_rect(), border_radius=12)
            surface.blit(temp_surface, self.rect.topleft)
            text_color = MENU_TEXT
        elif self.variant == "primary":
            color = MENU_ACCENT
            if hover:
                color = tuple(min(255, c + 15) for c in color)
            alpha_color = color + (self.alpha,)
            temp_surface = pygame.Surface(self.rect.size, pygame.SRCALPHA)
            pygame.draw.rect(temp_surface, alpha_color, temp_surface.get_rect(), border_radius=12)
            surface.blit(temp_surface, self.rect.topleft)
            text_color = (255, 255, 255)
        else:
            color = {
                "default": ACCENT,
                "danger": DANGER,
                "muted": MUTED,
                "panel": PANEL,
            }.get(self.variant, ACCENT)
            if hover:
                color = tuple(min(255, c + 22) for c in color)
            pygame.draw.rect(surface, color, self.rect, border_radius=6)
            text_color = TEXT if self.variant == "panel" else (255, 255, 255)

        label = font.render(self.label, True, text_color)
        label_rect = label.get_rect(center=self.rect.center)
        if self.variant in ("glass", "primary"):
            label.set_alpha(self.alpha)
        surface.blit(label, label_rect)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.action()
                return True
        return False
