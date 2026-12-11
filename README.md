# Haunted Mansion

An AI-assisted puzzle and escape game using BFS, DFS, Greedy Best-First Search and A*.

## Desktop game (Pygame)
    python -m pip install -r requirements-desktop.txt
    python main.py
    python -m pytest -v               # tests
    python -m analytics.benchmark     # numbers for the report

## Presentation page + browser game (Streamlit)
One scrolling page: title and team, the playable game, AI lab, levels, benchmark, live tests and a requirements checklist.
Edit your names in `project_info.py`.
Python builds the puzzles and runs BFS/DFS/Greedy/A*; `web_game.html` plays the game.
    python -m pip install -r requirements.txt
    python -m streamlit run streamlit_app.py

Controls (desktop): arrows move, H hint, C compare, Backspace back, S solve with your
chosen algorithm, 1-4 solve with BFS/DFS/Greedy/A*, R restart,
Esc menu. While watching an algorithm: Space pauses, F fast forwards.
F1 unlocks all levels for the demonstration.
