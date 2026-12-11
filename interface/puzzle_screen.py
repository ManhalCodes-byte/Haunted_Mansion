"""Draws the puzzle board and the side panel."""
import pygame

from interface import art
from interface.ui_components import (CYAN, GOLD, GREEN, GREY, RED, TEXT, THEMES,
                                     panel, text)

BOARD = pygame.Rect(30, 80, 561, 561)     # 561 divides well by 9, 13 and 17


def cell_rect(size, pos):
    cell = BOARD.width // size
    x = BOARD.x + (BOARD.width - cell * size) // 2
    y = BOARD.y + (BOARD.height - cell * size) // 2
    return pygame.Rect(x + pos[1] * cell, y + pos[0] * cell, cell, cell)


def draw_grid(screen, room, state, t, trail, path, show_ghost):
    p = room.puzzle
    _, base, light, floor, alt = THEMES[room.level]
    panel(screen, BOARD.inflate(18, 18), light, base)
    for r in range(p.size):
        for c in range(p.size):
            rect = cell_rect(p.size, (r, c))
            if p.grid[r][c]:
                art.wall(screen, rect, base, light)
            else:
                screen.fill(floor if (r + c) % 2 else alt, rect)
    for s in trail:
        screen.fill((135, 24, 36), cell_rect(p.size, p.position(s)).inflate(-3, -3))
    if trail and not path:                       # the state being expanded now
        screen.fill((240, 150, 40), cell_rect(p.size, p.position(trail[-1])).inflate(-3, -3))
    for s in path:
        screen.fill((45, 150, 150), cell_rect(p.size, p.position(s)).inflate(-12, -12))
    art.door(screen, cell_rect(p.size, p.exit), t)
    if room.number == 1 and not state[2]:
        art.key(screen, cell_rect(p.size, p.key), t)
    if room.number == 3:
        for i, spot in enumerate(p.runes):
            if not state[2] & (1 << i):
                art.rune(screen, cell_rect(p.size, spot), t)
    for s in room.hint_path:
        pygame.draw.rect(screen, GOLD, cell_rect(p.size, p.position(s)).inflate(-4, -4), 2)
    art.explorer(screen, cell_rect(p.size, p.position(state)))
    if show_ghost and room.ghost:
        rect = cell_rect(p.size, room.ghost)
        art.ghost(screen, rect.centerx, rect.centery - 2, rect.width * .38, t,
                  (255, 190, 200), (130, 10, 30), True)


def draw_tiles(screen, room, state, t):
    _, base, light, floor, _ = THEMES[room.level]
    panel(screen, BOARD.inflate(18, 18), light, floor)
    hint = room.hint_path[0] if room.hint_path else None
    for i, tile in enumerate(state):
        if not tile:
            continue
        r, c = divmod(i, 3)
        rect = pygame.Rect(BOARD.x + c * 187, BOARD.y + r * 187, 187, 187).inflate(-10, -10)
        marked = hint is not None and hint[i] == 0
        panel(screen, rect, GOLD if marked else light, base)
        if tile == room.puzzle.GOAL[i]:
            pygame.draw.circle(screen, GREEN, (rect.right - 20, rect.y + 20), 6)
        text(screen, tile, rect.center, 72, TEXT, True, True)


def draw_side(screen, room, mode, t):
    x = 630
    panel(screen, (x, 70, 440, 580))
    text(screen, f"{room.level} level", (x + 24, 90), 18, GREY)
    text(screen, room.puzzle.name, (x + 24, 114), 30, GOLD, True)
    clock = "no limit" if room.time_left is None else f"{max(0, int(room.time_left))} s"
    rows = [("Moves", f"{room.moves} / {room.budget}"), ("Time", clock),
            ("Hints", room.hints), ("Ghost brain", room.cfg["ghost"] if room.is_grid else "none")]
    for i, (name, value) in enumerate(rows):
        text(screen, name, (x + 24, 170 + i * 32), 19, GREY)
        text(screen, value, (x + 190, 170 + i * 32), 19, TEXT, True)
    text(screen, "Lives", (x + 24, 298), 19, GREY)
    for i in range(room.cfg["lives"]):
        alive = i < room.lives
        art.ghost(screen, x + 204 + i * 40, 308, 13, 0,
                  (150, 240, 200) if alive else (70, 62, 88), (30, 20, 50))
    goals = ["Reach the glowing door.", "Take the key, then reach the door.",
             "Order 1-8, blank bottom right.", "Collect 3 runes, then reach the door."]
    text(screen, goals[room.number], (x + 24, 340), 18, CYAN)
    # the friendly guide ghost and its speech bubble
    art.ghost(screen, x + 60, 420, 28, t)
    panel(screen, (x + 105, 378, 315, 90), CYAN, (24, 34, 58))
    words, line, lines = room.message.split(), "", []
    for word in words:
        if len(line + word) > 30:
            lines.append(line)
            line = ""
        line += word + " "
    for i, value in enumerate(lines + [line]):
        text(screen, value, (x + 118, 390 + i * 23), 17)
    text(screen, f"Mode: {mode}", (x + 24, 484), 17, GREY)
    if room.lives == 1:
        text(screen, "Last life!", (x + 320, 298), 19, RED, True)
