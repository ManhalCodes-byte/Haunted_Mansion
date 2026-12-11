"""AI Solve & Compare: table, three bar charts and a short explanation."""
import pygame

from interface.ui_components import CYAN, GOLD, GREEN, GREY, TEXT, panel, text

COLORS = [(90, 150, 240), (230, 140, 70), (180, 110, 230), (90, 210, 140)]


def chart(screen, x, title, results, getter, fmt):
    text(screen, title, (x, 322), 18, GOLD, True)
    values = [getter(r) or 0 for r in results]
    top = max(values) or 1
    for i, (r, value) in enumerate(zip(results, values)):
        height = max(2, int(130 * value / top))
        bx = x + i * 78
        pygame.draw.rect(screen, COLORS[i], (bx, 490 - height, 52, height), border_radius=4)
        text(screen, fmt(value), (bx + 26, 478 - height), 14, TEXT, False, True)
        text(screen, r["algorithm"], (bx + 26, 505), 14, GREY, False, True)


def explain(results):
    solved = [r for r in results if r["success"]]
    short = min(r["moves"] for r in solved)
    best = ", ".join(r["algorithm"] for r in solved if r["moves"] == short)
    least = min(solved, key=lambda r: len(r["explored"]))
    return [f"Shortest path ({short} moves): {best}.",
            f"Fewest states explored: {least['algorithm']} ({len(least['explored'])}).",
            "BFS spreads evenly. DFS dives deep. Greedy trusts h. A* balances g + h."]


def draw(screen, results):
    panel(screen, (30, 20, 1040, 580))
    text(screen, "AI Solve & Compare", (60, 38), 32, GOLD, True)
    text(screen, "All four started from the same puzzle state.", (60, 80), 17, GREY)
    xs = [60, 260, 420, 620, 800]
    for head, x in zip(["Algorithm", "Moves", "States explored", "Time (ms)", "Shortest?"], xs):
        text(screen, head, (x, 118), 18, CYAN, True)
    solved = [r["moves"] for r in results if r["success"]]
    for i, r in enumerate(results):
        y = 155 + i * 38
        shortest = r["success"] and r["moves"] == min(solved)
        row = [r["algorithm"], r["moves"] if r["success"] else "limit hit",
               len(r["explored"]), f"{r['time_ms']:.2f}", "yes" if shortest else "no"]
        pygame.draw.rect(screen, COLORS[i], (44, y + 4, 8, 18))
        for value, x in zip(row, xs):
            text(screen, value, (x, y), 19, GREEN if shortest and x == 800 else TEXT)
    chart(screen, 60, "Time (ms)", results, lambda r: r["time_ms"], lambda v: f"{v:.1f}")
    chart(screen, 410, "States explored", results, lambda r: len(r["explored"]), str)
    chart(screen, 760, "Path length", results, lambda r: r["moves"], str)
    for i, line in enumerate(explain(results)):
        text(screen, line, (60, 526 + i * 23), 16)
