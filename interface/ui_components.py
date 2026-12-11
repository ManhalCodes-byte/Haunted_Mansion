"""Colours, fonts, text and buttons."""
import pygame

W, H = 1100, 700
TEXT, GREY, GOLD = (238, 234, 250), (140, 132, 160), (232, 200, 90)
GREEN, RED, CYAN = (90, 210, 140), (225, 80, 95), (90, 220, 230)
PANEL, EDGE = (32, 24, 52), (110, 90, 160)

# One colour theme per level: background, wall, wall highlight, floor, floor alt
THEMES = {
    "Easy":   ((30, 18, 40), (112, 52, 92), (160, 84, 128), (50, 54, 94), (57, 62, 106)),
    "Medium": ((10, 14, 36), (44, 66, 138), (78, 112, 196), (20, 28, 62), (25, 35, 74)),
    "Hard":   ((22, 6, 14), (150, 62, 76), (205, 108, 116), (70, 18, 30), (80, 23, 36)),
}
_fonts = {}


def font(size, bold=False):
    if (size, bold) not in _fonts:
        _fonts[size, bold] = pygame.font.SysFont("georgia,timesnewroman", size, bold=bold)
    return _fonts[size, bold]


def text(screen, value, pos, size=20, color=TEXT, bold=False, center=False):
    image = font(size, bold).render(str(value), True, color)
    rect = image.get_rect()
    if center:
        rect.center = pos
    else:
        rect.topleft = pos
    screen.blit(image, rect)


def panel(screen, rect, border=EDGE, fill=PANEL):
    pygame.draw.rect(screen, fill, rect, border_radius=12)
    pygame.draw.rect(screen, border, rect, 2, border_radius=12)


class Buttons:
    """Buttons are re-registered each frame, then checked on click."""

    def __init__(self):
        self.items = []

    def add(self, screen, rect, label, action, size=20, enabled=True, color=EDGE):
        rect = pygame.Rect(rect)
        hover = enabled and rect.collidepoint(pygame.mouse.get_pos())
        panel(screen, rect, GOLD if hover else (color if enabled else (60, 55, 75)),
              (58, 44, 90) if hover else PANEL)
        text(screen, label, rect.center, size,
             (GOLD if hover else TEXT) if enabled else GREY, True, True)
        if enabled:
            self.items.append((rect, action))

    def click(self, pos):
        for rect, action in self.items:
            if rect.collidepoint(pos):
                action()
                return
