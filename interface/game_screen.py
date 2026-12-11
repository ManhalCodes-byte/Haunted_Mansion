"""All screens and input handling."""
import sys

import pygame

from ai_engine.search_runner import ALGORITHMS, compare
from core import progress
from core.level_manager import ROOM_NAMES, Room
from data.difficulty_settings import LEVELS, SETTINGS
from interface import ai_dashboard, art, brain_panel, puzzle_screen
from interface.ui_components import (CYAN, GOLD, GREEN, GREY, H, RED, TEXT, THEMES,
                                     W, Buttons, panel, text)

ARROWS = {pygame.K_UP: (-1, 0), pygame.K_DOWN: (1, 0),
          pygame.K_LEFT: (0, -1), pygame.K_RIGHT: (0, 1)}
ABOUT = {"BFS": "Level by level. Always shortest here.",
         "DFS": "Goes deep first. Often a long path.",
         "Greedy": "Chases the best estimate. Fast.",
         "A*": "Cost plus estimate. Shortest and focused."}
NUMBERS = [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4]
MODES = [("Solve It Yourself", "Play manually. Hints are there if you need them."),
         ("AI Hints", "Ask the friendly ghost for progressive hints."),
         ("AI Solve & Compare", "Watch BFS, DFS, Greedy and A* compete.")]


class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Haunted Mansion")
        self.screen = pygame.display.set_mode((W, H))
        self.buttons = Buttons()
        self.progress = progress.load()
        self.view = "menu"
        self.t = 0.0
        self.level = "Easy"
        self.number = 0
        self.room = None
        self.mode = MODES[0][0]
        self.results = None
        self.anim = None              # [result, frame]
        self.paused = self.fast = False
        self.frames = 0
        self.celebrate = 0
        self.algorithm = "A*"        # chosen by the player in the menu

    # ---------- actions ----------
    def go(self, view):
        self.celebrate = 0
        self.view = view

    def choose_level(self, level):
        self.level, self.number = level, 0
        self.go("map")

    def enter_room(self):
        self.room = Room(self.level, self.number)
        self.go("mode")

    def choose_mode(self, mode):
        self.mode = mode
        self.results = self.anim = None
        self.go("play")
        if mode == MODES[2][0]:
            self.open_dashboard()

    def open_dashboard(self):
        self.screen.fill((10, 8, 20))
        text(self.screen, "The spirits are searching...", (W // 2, H // 2), 30, GOLD, True, True)
        pygame.display.flip()
        # a solved room is compared from its starting state
        state = self.room.puzzle.start if self.room.solved else self.room.state
        self.results = compare(self.room.puzzle, state)
        self.anim = None
        if any(r["success"] for r in self.results):
            self.room.cleared = True     # the AI solved it, so allow Continue
        self.go("compare")

    def watch(self, index):
        self.anim = [self.results[index], 0]
        self.paused = self.fast = False
        self.go("play")

    def pick_algorithm(self, name):
        self.algorithm = name
        self.go("difficulty")

    def solve_with_ai(self, name=None):
        name = name or self.algorithm
        self.screen.fill((10, 8, 20))
        text(self.screen, f"{name} is searching...", (W // 2, H // 2), 30, GOLD, True, True)
        pygame.display.flip()
        if self.room.start_ai_solve(name):
            self.mode, self.frames = f"Solved by AI ({name})", 0

    def replay(self):
        self.room.reset()
        self.mode = MODES[0][0]
        self.room.message = "Same puzzle again. Try another way!"

    def use_hint(self):
        self.room.hint(self.algorithm)

    def toggle_pause(self):
        self.paused = not self.paused

    def toggle_fast(self):
        self.fast = not self.fast

    def play_myself(self):
        self.mode, self.anim = MODES[0][0], None
        if self.room.solved:
            self.room.reset()
        self.go("play")

    def next_room(self):
        self.anim = None
        self.progress["rooms"] += 1
        if self.number < 3:
            self.number += 1
            self.go("map")
        else:
            self.progress["wins"][self.level] += 1
            self.progress["unlocked"] = max(self.progress["unlocked"],
                                            min(3, LEVELS.index(self.level) + 2))
            self.go("win")
        progress.save(self.progress)

    def unlock_all(self):
        """Presentation shortcut (F1) so every level can be demonstrated."""
        self.progress["unlocked"] = 3

    def quit(self):
        pygame.quit()
        sys.exit()

    # ---------- input ----------
    def key(self, k):
        if k == pygame.K_F1:
            self.unlock_all()
        elif k == pygame.K_ESCAPE:
            self.anim = None
            self.go("play" if self.view == "compare" else "menu")
        elif k == pygame.K_RETURN and self.view in ("play", "compare") and self.room.cleared:
            self.next_room()
        elif self.view == "play" and self.anim:
            if k == pygame.K_SPACE:
                self.toggle_pause()
            elif k == pygame.K_f:
                self.toggle_fast()
        elif self.view == "play":
            if self.room.solved:
                if k == pygame.K_RETURN:
                    self.next_room()
                elif k == pygame.K_c:
                    self.open_dashboard()
                elif k == pygame.K_r:
                    self.replay()
                elif k in NUMBERS:
                    self.solve_with_ai(ALGORITHMS[NUMBERS.index(k)])
            elif k == pygame.K_BACKSPACE:
                self.go("mode")
            elif k in ARROWS:
                self.room.player_move(ARROWS[k])
            elif k == pygame.K_h:
                self.use_hint()
            elif self.room.auto_path:
                return
            elif k == pygame.K_s:
                self.solve_with_ai()
            elif k in NUMBERS:
                self.solve_with_ai(ALGORITHMS[NUMBERS.index(k)])
            elif k == pygame.K_c:
                self.open_dashboard()
            elif k == pygame.K_r:
                self.room.lose_life("Room restarted.")

    def update(self, dt):
        self.t += dt
        if self.view != "play":
            return
        if self.anim:
            if not self.paused:
                self.anim[1] += 4 if self.fast else 1
        elif self.room.auto_path:
            self.frames += 1
            if self.frames % 4 == 0:          # about 7 moves per second
                self.room.ai_step()
                if self.room.solved:
                    self.celebrate = 45 if len(self.room.tried) == 4 else 0
        elif self.celebrate:                  # all four tried: show the comparison
            self.celebrate -= 1
            if not self.celebrate:
                self.open_dashboard()
        else:
            self.room.tick(dt)
        if self.room.lives <= 0:
            self.progress["losses"] += 1
            progress.save(self.progress)
            self.go("lose")

    # ---------- screens ----------
    def draw(self):
        self.buttons.items = []
        getattr(self, "draw_" + self.view)()
        pygame.display.flip()

    def backdrop(self, title):
        art.night_sky(self.screen, self.t)
        text(self.screen, title, (W // 2, 70), 44, GOLD, True, True)

    def back(self, view="menu"):
        self.buttons.add(self.screen, (30, 640, 140, 42), "Back", lambda: self.go(view), 18)

    def draw_menu(self):
        art.night_sky(self.screen, self.t)
        art.mansion_silhouette(self.screen, self.t)
        text(self.screen, "HAUNTED MANSION", (W // 2, 110), 62, TEXT, True, True)
        text(self.screen, "An AI-assisted puzzle and escape game", (W // 2, 165), 22, CYAN, False, True)
        art.ghost(self.screen, 880, 380, 60, self.t)
        items = [("PLAY", lambda: self.go("algorithm")),
                 ("ALGORITHMS", lambda: self.go("algorithm")), ("HOW TO PLAY", lambda: self.go("how")),
                 ("STATS", lambda: self.go("stats")), ("QUIT", self.quit)]
        for i, (label, action) in enumerate(items):
            self.buttons.add(self.screen, (420, 220 + i * 76, 260, 58), label, action, 24)

    def draw_algorithm(self):
        self.backdrop("Choose your AI algorithm")
        text(self.screen, "It gives your hints and solves rooms when you press S.",
             (W // 2, 125), 20, CYAN, False, True)
        for i, name in enumerate(ALGORITHMS):
            y = 165 + i * 110
            self.buttons.add(self.screen, (370, y, 360, 62), name,
                             lambda value=name: self.pick_algorithm(value), 28,
                             color=GOLD if name == self.algorithm else GREY)
            text(self.screen, ABOUT[name], (W // 2, y + 82), 17, TEXT, False, True)
        self.back()

    def draw_how(self):
        self.backdrop("How to play")
        panel(self.screen, (170, 130, 760, 470))
        lines = ["Escape the mansion by clearing four rooms in order.",
                 "Arrow keys: walk, or slide a tile.",
                 "H: ask the ghost for a hint.    Backspace: go back.",
                 "C: compare all four.    S: solve with your algorithm.",
                 "1-4: solve with BFS, DFS, Greedy or A*.",
                 "R: restart room (costs a life).",
                 "Esc: main menu, or close the comparison.", "",
                 "A red ghost hunts you in the maze rooms.",
                 "Run out of moves or time, or get caught, and you lose a life.",
                 "Lose all lives in a room and the game is over.",
                 "Clear Easy to unlock Medium, and Medium to unlock Hard.",
                 "(F1 unlocks every level for a demonstration.)"]
        for i, line in enumerate(lines):
            text(self.screen, line, (210, 145 + i * 34), 20)
        self.back()

    def draw_stats(self):
        self.backdrop("Stats")
        panel(self.screen, (320, 150, 460, 330))
        rows = [(f"{level} wins", self.progress["wins"][level]) for level in LEVELS]
        rows += [("Rooms cleared", self.progress["rooms"]), ("Games lost", self.progress["losses"]),
                 ("Levels unlocked", f"{self.progress['unlocked']} / 3")]
        for i, (name, value) in enumerate(rows):
            text(self.screen, name, (360, 180 + i * 46), 22)
            text(self.screen, value, (680, 180 + i * 46), 22, GOLD, True)
        self.back()

    def draw_difficulty(self):
        self.backdrop("Choose your difficulty")
        for i, level in enumerate(LEVELS):
            cfg, theme = SETTINGS[level], THEMES[level]
            x = 70 + i * 330
            open_ = i < self.progress["unlocked"]
            panel(self.screen, (x, 140, 300, 470), theme[2], theme[0])
            preview = pygame.Rect(x + 30, 165, 240, 200)
            for r in range(5):
                for c in range(6):
                    rect = pygame.Rect(preview.x + c * 40, preview.y + r * 40, 40, 40)
                    if r in (0, 4) or (r == 2 and c in (1, 2, 4)):
                        art.wall(self.screen, rect, theme[1], theme[2])
                    else:
                        self.screen.fill(theme[3] if (r + c) % 2 else theme[4], rect)
            art.ghost(self.screen, x + 90 + i * 40, 240, 22, self.t + i)
            text(self.screen, level.upper(), (x + 150, 395), 30, TEXT, True, True)
            text(self.screen, cfg["tag"], (x + 150, 428), 18, [GREEN, GOLD, RED][i], True, True)
            text(self.screen, cfg["about"], (x + 150, 462), 17, TEXT, False, True)
            clock = "no time limit" if not cfg["seconds"] else f"{cfg['seconds']} s per room"
            text(self.screen, f"{cfg['hints']} hint(s), {clock}", (x + 150, 490), 17, GREY, False, True)
            self.buttons.add(self.screen, (x + 60, 530, 180, 52),
                             "Enter" if open_ else "Locked",
                             lambda value=level: self.choose_level(value), enabled=open_)
        self.back("algorithm")

    def draw_map(self):
        self.backdrop(f"The Mansion: {self.level} ({self.algorithm})")
        spots = [(80, 360), (340, 170), (600, 360), (860, 170)]
        for a, b in zip(spots, spots[1:]):
            pygame.draw.line(self.screen, GREY, (a[0] + 90, a[1] + 80), (b[0] + 90, b[1] + 80), 8)
        theme = THEMES[self.level]
        for i, (x, y) in enumerate(spots):
            done, here = i < self.number, i == self.number
            panel(self.screen, (x, y, 190, 180), GREEN if done else GOLD if here else GREY, theme[1])
            text(self.screen, f"Room {i + 1}", (x + 95, y + 28), 18, TEXT, False, True)
            text(self.screen, ROOM_NAMES[i], (x + 95, y + 58), 18, GOLD, True, True)
            if here:
                art.ghost(self.screen, x + 95, y + 105, 20, self.t)
                self.buttons.add(self.screen, (x + 35, y + 133, 120, 36), "Enter", self.enter_room, 17)
            else:
                text(self.screen, "Cleared" if done else "Locked", (x + 95, y + 125), 20,
                     GREEN if done else GREY, True, True)
        self.back("difficulty")

    def draw_mode(self):
        self.backdrop(self.room.puzzle.name)
        text(self.screen, "Choose how to solve this puzzle", (W // 2, 130), 22, CYAN, False, True)
        for i, (name, about) in enumerate(MODES):
            y = 180 + i * 135
            self.buttons.add(self.screen, (300, y, 500, 70), name,
                             lambda value=name: self.choose_mode(value), 26)
            text(self.screen, about, (W // 2, y + 94), 18, TEXT, False, True)
        self.back("map")

    def draw_play(self):
        room, state, trail, path = self.room, self.room.state, [], []
        shown = 0
        self.screen.fill(THEMES[room.level][0])
        if self.anim:
            result, frame = self.anim
            explored, route = result["explored"], result["path"]
            speed = max(1, len(explored) // 150)
            shown = frame * speed
            trail = explored[:shown]
            state = explored[0]
            if shown >= len(explored) and route:
                step = (frame - len(explored) // speed) // 3
                stride = max(1, len(route) // 100)       # skip moves on very long paths
                at = max(0, min(step * stride, len(route) - 1))
                state, path = route[at], route
            elif not room.is_grid and trail:
                state = trail[-1]
        if room.is_grid:
            puzzle_screen.draw_grid(self.screen, room, state, self.t, trail, path, not self.anim)
        else:
            puzzle_screen.draw_tiles(self.screen, room, state, self.t)
        if self.anim:
            brain_panel.draw(self.screen, room, self.anim[0], shown, self.paused, self.fast)
        else:
            puzzle_screen.draw_side(self.screen, room,
                                    f"{self.mode} | Algorithm: {self.algorithm}", self.t)
        text(self.screen, f"Room {room.number + 1} of 4", (30, 25), 26, GOLD, True)
        b = self.buttons
        if not self.anim:
            b.add(self.screen, (450, 18, 140, 44), "Back", lambda: self.go("mode"), 18)
        if self.anim:
            b.add(self.screen, (650, 505, 195, 40), "Pause", self.toggle_pause, 17)
            b.add(self.screen, (860, 505, 190, 40), "Fast forward", self.toggle_fast, 17)
            b.add(self.screen, (650, 553, 195, 40), "Results", lambda: self.go("compare"), 17)
            b.add(self.screen, (860, 553, 190, 40), "Play myself", self.play_myself, 17)
            if self.room.cleared:
                b.add(self.screen, (650, 601, 400, 44), "Continue", self.next_room, 20,
                      color=GREEN)
        elif room.auto_path:
            b.add(self.screen, (650, 580, 400, 46), "Menu (Esc)", lambda: self.go("menu"), 18)
        else:
            if room.solved:
                b.add(self.screen, (650, 520, 400, 46), "Compare all 4 (C)",
                      self.open_dashboard, 20, color=GOLD)
                b.add(self.screen, (650, 580, 195, 46), "Replay (R)", self.replay, 18)
                b.add(self.screen, (860, 580, 190, 46), "Continue", self.next_room, 20,
                      color=GREEN)
            else:
                b.add(self.screen, (650, 520, 195, 46), f"Hint (H): {room.hints}",
                      self.use_hint, 18, room.hints > 0)
                b.add(self.screen, (860, 520, 190, 46), "AI Compare (C)",
                      self.open_dashboard, 18)
                b.add(self.screen, (650, 580, 195, 46), "Restart (R)",
                      lambda: room.lose_life("Room restarted."), 18)
                if room.cleared:
                    b.add(self.screen, (860, 580, 190, 46), "Continue", self.next_room, 20,
                          color=GREEN)
                else:
                    b.add(self.screen, (860, 580, 190, 46), "Menu (Esc)",
                          lambda: self.go("menu"), 18)
            text(self.screen, "Solve with:", (500, 662), 18, GOLD, True)
            for i, name in enumerate(ALGORITHMS):
                done = name in room.tried
                b.add(self.screen, (630 + i * 112, 654, 104, 40),
                      f"{name} done" if done else f"{i + 1}: {name}",
                      lambda value=name: self.solve_with_ai(value), 15,
                      color=GOLD if done else GREEN)

    def draw_compare(self):
        self.screen.fill((10, 8, 20))
        ai_dashboard.draw(self.screen, self.results)
        for i, r in enumerate(self.results):
            self.buttons.add(self.screen, (30 + i * 160, 625, 148, 48), f"Watch {r['algorithm']}",
                             lambda value=i: self.watch(value), 18)
        self.buttons.add(self.screen, (670, 625, 195, 48), "Play it myself", self.play_myself, 18)
        if self.room.cleared:
            self.buttons.add(self.screen, (880, 625, 190, 48), "Continue", self.next_room, 20,
                             color=GREEN)

    def ending(self, title, color, line):
        art.night_sky(self.screen, self.t)
        art.mansion_silhouette(self.screen, self.t)
        text(self.screen, title, (W // 2, 180), 58, color, True, True)
        text(self.screen, line, (W // 2, 260), 22, TEXT, False, True)
        art.ghost(self.screen, W // 2, 380, 55, self.t)
        self.buttons.add(self.screen, (420, 500, 260, 60), "Main Menu", lambda: self.go("menu"), 24)

    def draw_win(self):
        self.ending("YOU ESCAPED!", GREEN, f"All four rooms cleared on {self.level}.")

    def draw_lose(self):
        self.ending("GAME OVER", RED, "The mansion keeps another guest...")

    def run(self):
        clock = pygame.time.Clock()
        while True:
            dt = min(clock.tick(30) / 1000, 0.1)   # a long AI search must not eat the timer
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.quit()
                elif event.type == pygame.KEYDOWN:
                    self.key(event.key)
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.buttons.click(event.pos)
            self.update(dt)
            self.draw()
