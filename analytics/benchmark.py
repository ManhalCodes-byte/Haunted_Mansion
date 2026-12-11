"""Experiment for the report. Run:  python -m analytics.benchmark
Averages each algorithm over many puzzles per room and level."""
import csv
import random

from ai_engine.search_runner import ALGORITHMS, search
from core.level_manager import ROOM_NAMES, build_puzzle
from data.difficulty_settings import LEVELS, SETTINGS


def collect(samples=20, levels=LEVELS):
    """Identical puzzles go to all four algorithms. Returns a list of row dicts."""
    rows = []
    for level in levels:
        for number, room in enumerate(ROOM_NAMES):
            for name in ALGORITHMS:
                random.seed(number)
                puzzles = [build_puzzle(number, SETTINGS[level]) for _ in range(samples)]
                results = [search(p, p.start, name) for p in puzzles]
                solved = [r for r in results if r["success"]]
                rows.append({"Level": level, "Room": room, "Algorithm": name,
                             "Avg moves": round(sum(r["moves"] for r in solved) / max(1, len(solved)), 1),
                             "Avg states explored": round(sum(len(r["explored"]) for r in results) / samples),
                             "Avg time (ms)": round(sum(r["time_ms"] for r in results) / samples, 3),
                             "Solved": f"{len(solved)}/{samples}"})
    return rows


def run(samples=20):
    rows = collect(samples)
    for row in rows:
        print(*row.values(), sep=" | ")
    with open("benchmark_results.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    run()
