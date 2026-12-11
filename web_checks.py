"""Live test run for the project page (same ideas as tests/test_game.py, no pytest needed)."""
import random

from ai_engine.search_runner import ALGORITHMS, search
from core.level_manager import Room
from data.difficulty_settings import LEVELS


def valid(puzzle, path):
    return all(b in puzzle.neighbors(a) for a, b in zip(path, path[1:]))


def run_checks():
    rows = []

    def add(group, name, ok, detail=""):
        rows.append({"Group": group, "Test": name, "Result": "PASS" if ok else "FAIL", "Detail": detail})

    for level in LEVELS:
        for number in range(4):
            for name in ALGORITHMS:
                ok = True
                for seed in range(3):
                    random.seed(seed)
                    puzzle = Room(level, number).puzzle
                    result = search(puzzle, puzzle.start, name)
                    ok &= result["success"] and puzzle.is_goal(result["path"][-1]) and valid(puzzle, result["path"])
                add("Every algorithm solves every room", f"{level} / room {number + 1} / {name}", ok, "3 random puzzles")
    for number in range(4):
        ok, detail = True, ""
        for seed in range(15):
            random.seed(seed)
            puzzle = Room("Hard", number).puzzle
            a, b = search(puzzle, puzzle.start, "A*")["moves"], search(puzzle, puzzle.start, "BFS")["moves"]
            ok &= a == b
        add("A* is optimal", f"Hard / room {number + 1}: A* length equals BFS length", ok, "15 random puzzles")
    puzzle = Room("Easy", 1).puzzle
    add("Game rules", "Locked room needs the key", not puzzle.is_goal((*puzzle.exit, False)) and puzzle.is_goal((*puzzle.exit, True)))
    puzzle = Room("Easy", 3).puzzle
    add("Game rules", "Ancient Seal needs all three runes", not puzzle.is_goal((*puzzle.exit, 3)) and puzzle.is_goal((*puzzle.exit, 7)))
    room = Room("Easy", 0)
    room.moves = 5
    room.lose_life("test")
    add("Game rules", "Losing a life resets the room", room.lives == 2 and room.moves == 0)
    room = Room("Hard", 0)
    room.hint()
    room.hint()
    add("Game rules", "Hint limit is enforced (Hard = 1 hint)", room.hints == 0)
    return rows
