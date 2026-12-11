"""All artwork is drawn in code (original, no image files needed)."""
import math
import random

import pygame

from interface.ui_components import W, H, CYAN, GOLD

_rng = random.Random(7)
STARS = [(_rng.randrange(W), _rng.randrange(430), _rng.random() * 6) for _ in range(130)]


def night_sky(screen, t):
    for y in range(0, H, 4):
        k = y / H
        pygame.draw.rect(screen, (int(12 + 70 * k * k), int(10 + 14 * k), int(34 + 46 * k)),
                         (0, y, W, 4))
    for x, y, phase in STARS:
        shine = int(150 + 100 * math.sin(t * 2 + phase))
        screen.fill((shine, shine, 255), (x, y, 2, 2))
    pygame.draw.circle(screen, (242, 232, 190), (940, 110), 52)
    pygame.draw.circle(screen, (22, 14, 44), (962, 96), 46)


def mansion_silhouette(screen, t):
    dark = (10, 6, 18)
    pygame.draw.polygon(screen, dark, [(0, 700), (0, 610), (260, 560), (700, 600),
                                       (1100, 540), (1100, 700)])
    for x, w, h in [(40, 70, 230), (110, 150, 150), (260, 60, 200)]:
        pygame.draw.rect(screen, dark, (x, 600 - h, w, h))
        pygame.draw.polygon(screen, dark, [(x - 10, 600 - h), (x + w // 2, 545 - h),
                                           (x + w + 10, 600 - h)])
    for i, (x, y) in enumerate([(66, 420), (66, 480), (140, 490), (190, 490),
                                (282, 440), (140, 540), (282, 510)]):
        glow = int(190 + 50 * math.sin(t * 3 + i * 1.7))
        pygame.draw.rect(screen, (glow, int(glow * .7), 60), (x, y, 16, 24), border_radius=8)


def ghost(screen, x, y, r, t, body=(236, 240, 255), eye=(40, 60, 140), angry=False):
    y += math.sin(t * 3) * r * .12
    pygame.draw.circle(screen, body, (int(x), int(y)), int(r))
    pygame.draw.rect(screen, body, (x - r, y, 2 * r, r * .8))
    for i in range(3):
        pygame.draw.circle(screen, body, (int(x - r * .66 + i * r * .66), int(y + r * .8)),
                           int(r * .34))
    for side in (-1, 1):
        pygame.draw.circle(screen, eye, (int(x + side * r * .36), int(y - r * .1)),
                           max(2, int(r * .18)))
        if angry:
            pygame.draw.line(screen, eye, (x + side * r * .65, y - r * .55),
                             (x + side * r * .12, y - r * .3), max(1, int(r * .12)))
    pygame.draw.ellipse(screen, eye, (x - r * .14, y + r * .22, r * .28, r * .3))


def explorer(screen, rect):
    x, y = rect.center
    r = rect.width / 2
    pygame.draw.ellipse(screen, (70, 150, 100), (x - r * .55, y - r * .1, r * 1.1, r))
    pygame.draw.circle(screen, (240, 200, 165), (x, int(y - r * .25)), int(r * .4))
    pygame.draw.ellipse(screen, (160, 100, 220), (x - r * .65, y - r * .75, r * 1.3, r * .42))
    for side in (-1, 1):
        pygame.draw.circle(screen, (30, 20, 40), (int(x + side * r * .15), int(y - r * .22)),
                           max(1, int(r * .08)))


def wall(screen, rect, base, light):
    pygame.draw.rect(screen, base, rect)
    pygame.draw.rect(screen, light, (rect.x, rect.y, rect.width, max(2, rect.height // 5)))
    dark = [c // 2 for c in base]
    pygame.draw.line(screen, dark, (rect.x, rect.centery), (rect.right, rect.centery))
    pygame.draw.line(screen, dark, (rect.centerx, rect.centery), (rect.centerx, rect.bottom))


def door(screen, rect, t):
    glow = int(170 + 60 * math.sin(t * 4))
    pygame.draw.rect(screen, (40, glow, 110), rect.inflate(-4, -2),
                     border_top_left_radius=rect.width // 2,
                     border_top_right_radius=rect.width // 2)
    pygame.draw.circle(screen, GOLD, (rect.centerx + rect.width // 6, rect.centery),
                       max(2, rect.width // 10))


def key(screen, rect, t):
    x, y = rect.centerx, rect.centery + math.sin(t * 4) * 2
    r = rect.width // 5
    pygame.draw.circle(screen, GOLD, (x - r, int(y)), r, max(2, r // 2))
    pygame.draw.line(screen, GOLD, (x, y), (x + r * 2, y), max(2, r // 2))
    pygame.draw.line(screen, GOLD, (x + r * 2, y), (x + r * 2, y + r), max(2, r // 2))


def rune(screen, rect, t):
    r = rect.width * (.3 + .05 * math.sin(t * 5))
    x, y = rect.center
    pygame.draw.polygon(screen, CYAN, [(x, y - r), (x + r, y), (x, y + r), (x - r, y)])
    pygame.draw.circle(screen, (230, 255, 255), (x, y), max(1, int(r / 3)))
