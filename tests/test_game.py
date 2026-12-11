"""Run:  python -m pytest -v"""
import random

import pytest

from ai_engine.search_runner import ALGORITHMS, search
from core.level_manager import Room
from data.difficulty_settings import LEVELS


@pytest.mark.parametrize("level", LEVELS)
@pytest.mark.parametrize("number", [0, 1, 2, 3])
@pytest.mark.parametrize("name", ALGORITHMS)
def test_algorithm_solves_room(level, number, name):
    for seed in range(3):
        random.seed(seed)
        puzzle = Room(level, number).puzzle
        result = search(puzzle, puzzle.start, name)
        path = result["path"]
        assert result["success"] and puzzle.is_goal(path[-1])
        assert all(b in puzzle.neighbors(a) for a, b in zip(path, path[1:]))


@pytest.mark.parametrize("number", [0, 1, 2, 3])
def test_astar_matches_bfs(number):
    for seed in range(15):
        random.seed(seed)
        puzzle = Room("Hard", number).puzzle
        assert (search(puzzle, puzzle.start, "A*")["moves"]
                == search(puzzle, puzzle.start, "BFS")["moves"])


def test_key_is_required():
    puzzle = Room("Easy", 1).puzzle
    assert not puzzle.is_goal((*puzzle.exit, False))
    assert puzzle.is_goal((*puzzle.exit, True))


def test_all_runes_are_required():
    puzzle = Room("Easy", 3).puzzle
    assert not puzzle.is_goal((*puzzle.exit, 0b011))
    assert puzzle.is_goal((*puzzle.exit, 0b111))


def test_losing_a_life_resets_room():
    room = Room("Easy", 0)
    room.moves = 5
    room.lose_life("test")
    assert room.lives == 2 and room.moves == 0


def test_hint_limit():
    room = Room("Hard", 0)
    room.hint()
    room.hint()
    assert room.hints == 0 and "no hints" in room.message


@pytest.mark.parametrize("name", ALGORITHMS)
@pytest.mark.parametrize("number", [0, 1, 2, 3])
def test_solve_with_ai_finishes_room(number, name):
    random.seed(number)
    room = Room("Hard", number)
    assert room.start_ai_solve(name)
    while room.auto_path:
        room.ai_step()
    assert room.solved and room.lives == room.cfg["lives"]


def test_ghost_moves_if_player_stands_still():
    random.seed(1)
    room = Room("Hard", 0)
    room.moves = 1
    before = room.ghost
    room.tick(room.cfg["idle"])
    assert room.ghost != before
