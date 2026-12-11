"""Haunted Mansion: one-page project presentation.   Run:  streamlit run streamlit_app.py
Python builds the puzzles and runs BFS, DFS, Greedy and A*; the game plays in the browser."""
import json
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

import project_info as info
from ai_engine.search_runner import ALGORITHMS
from analytics.benchmark import collect
from data.difficulty_settings import LEVELS, SETTINGS
from web_checks import run_checks
from web_data import build_level

st.set_page_config(page_title=f"{info.TITLE} | AI Project", page_icon="👻", layout="wide",
                   initial_sidebar_state="collapsed")

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel+Decorative:wght@700;900&family=Cinzel:wght@500;700&family=Crimson+Text:wght@400;600&display=swap');
:root{--gold:#e8c85a;--mute:#a79fc4;--line:#4d3f7a}
.stApp{background:radial-gradient(ellipse at 50% -10%,#2b1f55 0%,#0b0814 55%)!important;color:#eeeafa}
header[data-testid="stHeader"],#MainMenu,footer{visibility:hidden;height:0}
.block-container{max-width:1180px;padding-top:0!important}
html{scroll-behavior:smooth}
html,body,[class*="css"],.stMarkdown,p,li{font-family:'Crimson Text',Georgia,serif;font-size:18px}
h1,h2,h3{font-family:'Cinzel',serif!important;letter-spacing:.04em}
.nav{position:fixed;top:0;left:0;right:0;z-index:1000000;display:flex;gap:6px;justify-content:center;flex-wrap:wrap;padding:10px;background:rgba(11,8,20,.95);border-bottom:1px solid #4d3f7a}
div[id="game"],div[id="ai"],div[id="levels"],div[id="results"],div[id="tests"],div[id="rubric"]{scroll-margin-top:70px}
.hero{margin-top:56px}
.nav a{font-family:'Cinzel',serif;font-size:13px;letter-spacing:.1em;text-transform:uppercase;color:#cfc6ec!important;text-decoration:none;padding:6px 14px;border-radius:99px;border:1px solid transparent}
.nav a:hover{border-color:var(--gold);color:var(--gold)!important}
.hero{position:relative;overflow:hidden;text-align:center;padding:64px 20px 40px;border-radius:0 0 28px 28px}
.hero .stars{position:absolute;inset:0;background-image:radial-gradient(2px 2px at 20px 30px,#fff,transparent),radial-gradient(1.5px 1.5px at 120px 80px,#cbd,transparent),radial-gradient(2px 2px at 220px 20px,#fff,transparent),radial-gradient(1.5px 1.5px at 330px 110px,#fde,transparent),radial-gradient(2px 2px at 450px 50px,#fff,transparent);background-size:480px 140px;opacity:.7;animation:tw 4s ease-in-out infinite alternate}
@keyframes tw{to{opacity:.3}}
.moon{position:absolute;right:9%;top:30px;width:90px;height:90px;border-radius:50%;background:radial-gradient(circle at 35% 35%,#fff8d8,#e6d99a);box-shadow:0 0 70px 20px rgba(255,235,170,.28)}
.hero svg{position:absolute;left:0;bottom:0;width:100%;height:150px;opacity:.95}
.ghostf{position:absolute;font-size:52px;animation:fl 4s ease-in-out infinite;filter:drop-shadow(0 0 14px #9cf)}
@keyframes fl{50%{transform:translateY(-16px)}}
.hero h1{position:relative;font-family:'Cinzel Decorative',serif!important;font-weight:900;font-size:clamp(40px,8vw,84px);margin:0;line-height:1.02;color:#f6f0ff;text-shadow:0 0 36px rgba(170,130,255,.8),0 5px 0 #1a1030}
.hero .sub{position:relative;font-family:'Cinzel',serif;color:var(--gold);letter-spacing:.2em;text-transform:uppercase;font-size:15px;margin:14px 0 18px}
.hero .desc{position:relative;max-width:760px;margin:0 auto 22px;color:#d6cdf2;font-size:20px;line-height:1.5}
.chips{position:relative;display:flex;gap:8px;justify-content:center;flex-wrap:wrap;margin-bottom:26px}
.chip{font-family:'Cinzel',serif;font-size:12px;padding:6px 14px;border-radius:99px;border:1px solid #6e5aa0;color:#e8e0ff;background:rgba(20,12,40,.7)}
.cta{position:relative;display:inline-block;font-family:'Cinzel',serif;font-weight:700;letter-spacing:.12em;color:var(--gold)!important;text-decoration:none;border:2px solid var(--gold);padding:13px 34px;border-radius:99px;background:rgba(20,12,40,.75);box-shadow:0 0 30px -4px var(--gold);margin-bottom:150px}
.team{display:flex;gap:14px;justify-content:center;flex-wrap:wrap;margin:6px 0 10px}
.member{display:flex;gap:12px;align-items:center;min-width:290px;background:linear-gradient(145deg,#241a48,#150f2a);border:1px solid var(--line);border-radius:16px;padding:14px 18px}
.avatar{width:50px;height:50px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-family:'Cinzel',serif;font-weight:900;font-size:20px;color:#1a1030;background:linear-gradient(135deg,var(--gold),#f0a1c8)}
.member b{font-family:'Cinzel',serif;font-size:18px;display:block}.member span{color:var(--mute);font-size:15px;display:block}
.meta{text-align:center;color:var(--mute);font-size:17px;margin-bottom:6px}.meta b{color:#eeeafa}
.sec{margin:60px 0 6px;text-align:center}.sec h2{font-family:'Cinzel Decorative',serif!important;color:var(--gold);font-size:34px;margin:0;text-shadow:0 0 20px rgba(232,200,90,.35)}
.sec p{color:var(--mute);margin:6px auto 0;max-width:760px}
.grid{display:grid;gap:14px;margin:18px 0}.g4{grid-template-columns:repeat(auto-fit,minmax(240px,1fr))}.g3{grid-template-columns:repeat(auto-fit,minmax(300px,1fr))}
.acard{background:linear-gradient(160deg,#241a48,#130e26);border:1px solid var(--line);border-radius:18px;padding:18px;position:relative;overflow:hidden}
.acard::before{content:"";position:absolute;inset:0 0 auto 0;height:4px;background:var(--c,#e8c85a)}
.acard h3{margin:4px 0 2px;color:var(--c,#e8c85a);font-size:24px}.acard .t{color:#6fe3ea;font-family:'Cinzel',serif;font-size:12px;letter-spacing:.1em;text-transform:uppercase}
.acard p{margin:8px 0;font-size:16.5px;line-height:1.35;color:#d9d1f2}.acard code{color:var(--gold);background:#0e0a1c;padding:1px 6px;border-radius:5px}
.kv{display:flex;justify-content:space-between;border-top:1px solid #35295c;padding:5px 0;font-size:15.5px;color:var(--mute)}.kv b{color:#fff;font-weight:600;text-align:right}
.mini{display:grid;gap:1px;margin:8px auto;width:fit-content;padding:3px;background:#0a0716;border-radius:8px;border:1px solid #3c3260}
.mini i{display:block}
.flow{display:flex;gap:8px;align-items:stretch;flex-wrap:wrap;justify-content:center;margin:16px 0}.flow div{flex:1;min-width:150px;background:#1a1330;border:1px solid var(--line);border-radius:14px;padding:12px;text-align:center;font-size:15.5px}.flow b{display:block;font-family:'Cinzel',serif;color:var(--gold);font-size:14px;margin-bottom:3px}
.flow span{align-self:center;color:var(--gold);font-size:22px}
table.rt{width:100%;border-collapse:collapse;font-size:16.5px}table.rt th{font-family:'Cinzel',serif;color:#6fe3ea;font-size:12px;letter-spacing:.1em;text-align:left;padding:9px;border-bottom:2px solid var(--line)}table.rt td{padding:9px;border-bottom:1px solid #2c2250;vertical-align:top}
.foot{text-align:center;color:var(--mute);margin:60px 0 30px;font-size:15px}
div[data-testid="stRadio"] label p{font-size:16px!important}
.stButton>button{font-family:'Cinzel',serif;letter-spacing:.06em;border:1px solid var(--line);background:linear-gradient(180deg,#2c2152,#1a1332);color:#eeeafa;border-radius:12px}
.stButton>button:hover{border-color:var(--gold);color:var(--gold)}
</style>
"""
COLORS = {"BFS": "#5a96f0", "DFS": "#e68c46", "Greedy": "#b46ee6", "A*": "#5ad28c"}


def section(anchor, title, text=""):
    st.markdown(f'<div id="{anchor}"></div><div class="sec"><h2>{title}</h2><p>{text}</p></div>',
                unsafe_allow_html=True)


@st.cache_data(show_spinner="The spirits are building the mansion...")
def cached_level(level, seed):
    return build_level(level, seed)


@st.cache_data(show_spinner="Running 20 puzzles per room, level and algorithm...")
def cached_benchmark():
    return collect(20)


def mini_board(room, result, theme):
    """A small picture of what one algorithm explored (red) and its final path (teal)."""
    size = room["size"]
    seen = {tuple(room["states"][i][:2]) for i in result["order"]}
    path = {tuple(room["states"][i][:2]) for i in result["path"]}
    cells = []
    for r in range(size):
        for c in range(size):
            color = theme[1] if room["grid"][r][c] else theme[3]
            if (r, c) in seen:
                color = "#a02438"
            if (r, c) in path:
                color = "#2fd4c0"
            if [r, c] == room["exit"]:
                color = "#6dff9c"
            if (r, c) == (0, 0):
                color = "#ffd24a"
            cells.append(f'<i style="background:{color};width:9px;height:9px"></i>')
    return (f'<div class="mini" style="grid-template-columns:repeat({size},9px)">{"".join(cells)}</div>')


# ------------------------------------------------------------------ page
st.markdown(CSS, unsafe_allow_html=True)
st.markdown("""<div class="nav"><a href="#game" target="_self">▶ Play</a><a href="#ai" target="_self">AI Lab</a>
<a href="#levels" target="_self">Levels</a><a href="#results" target="_self">Results</a>
<a href="#tests" target="_self">Testing</a><a href="#rubric" target="_self">Requirements</a></div>""",
            unsafe_allow_html=True)

chips = "".join(f'<span class="chip">{c}</span>' for c in
                ["Python", "BFS", "DFS", "Greedy Best-First", "A* Search", "Pygame + Browser", "Streamlit", "3 Difficulty Levels"])
st.markdown(f"""
<div class="hero"><div class="stars"></div><div class="moon"></div>
<span class="ghostf" style="left:8%;top:150px">👻</span><span class="ghostf" style="right:12%;top:260px;animation-delay:1.5s;font-size:40px">👻</span>
<h1>{info.TITLE.upper().replace(" ", "<br>")}</h1>
<div class="sub">{info.SUBTITLE}</div>
<div class="desc">{info.DESCRIPTION}</div>
<div class="chips">{chips}</div>
<a class="cta" href="#game" target="_self">ENTER THE MANSION ↓</a>
<svg viewBox="0 0 1200 150" preserveAspectRatio="none"><path fill="#090514" d="M0 150V95Q200 60 380 90T760 80T1200 70V150Z"/>
<g fill="#090514"><rect x="90" y="40" width="190" height="110"/><rect x="110" y="0" width="52" height="60"/><rect x="230" y="14" width="46" height="50"/>
<path d="M82 40L185 -10L288 40Z"/><path d="M100 0L136 -30L172 0Z"/></g>
<g fill="#ffc45a"><rect x="124" y="14" width="12" height="18"/><rect x="104" y="70" width="12" height="18"/><rect x="170" y="70" width="12" height="18"/><rect x="240" y="70" width="12" height="18"/></g></svg>
</div>
""", unsafe_allow_html=True)

members = "".join(
    f'<div class="member"><div class="avatar">{m["name"][:1]}</div><div><b>{m["name"]}</b>'
    f'<span>{m["id"]}</span><span>{m["role"]}</span></div></div>' for m in info.TEAM)
st.markdown(f'<div class="team">{members}</div>'
            f'<div class="meta"><b>{info.COURSE}</b><br>{info.UNIVERSITY} &nbsp;·&nbsp; Instructor: {info.INSTRUCTOR}</div>',
            unsafe_allow_html=True)

# ---------------------------------------------------------------- game
section("game", "The Game", "Choose your algorithm and difficulty inside the game. Click the board once, then use the arrow keys.")
if "seed" not in st.session_state:
    st.session_state.seed = 1
if st.button("🔄 New mansion"):
    st.session_state.seed += 1
data = {name: cached_level(name, st.session_state.seed) for name in LEVELS}
page = Path(__file__).with_name("web_game.html").read_text(encoding="utf-8")
page = page.replace("__DATA__", json.dumps(data))
if hasattr(st, "iframe"):
    st.iframe(page, height=880)
else:
    components.html(page, height=880, scrolling=True)

# ---------------------------------------------------------------- AI lab
section("ai", "AI Lab", "Four search algorithms share one framework. Each one gets the same puzzle and returns the same result format.")
st.markdown("""
<div class="flow"><div><b>Puzzle</b>start, goal, neighbours, heuristic</div><span>➜</span>
<div><b>Search runner</b>same puzzle to all four</div><span>➜</span>
<div><b>BFS · DFS · Greedy · A*</b>path, states explored, time</div><span>➜</span>
<div><b>Game</b>hints, ghost, solve, compare</div></div>
<div class="grid g4">
<div class="acard" style="--c:#5a96f0"><div class="t">Queue · FIFO</div><h3>BFS</h3><p>Expands the oldest state first, level by level. Every move costs 1, so the first path found is the shortest.</p>
<div class="kv">Optimal<b>Yes (equal costs)</b></div><div class="kv">Used in game<b>move budget, Solve</b></div></div>
<div class="acard" style="--c:#e68c46"><div class="t">Stack · LIFO</div><h3>DFS</h3><p>Follows one branch as deep as possible before backing up. Uses little memory but returns long, winding paths.</p>
<div class="kv">Optimal<b>No</b></div><div class="kv">Used in game<b>Solve, comparison</b></div></div>
<div class="acard" style="--c:#b46ee6"><div class="t">Priority queue · h</div><h3>Greedy</h3><p>Always expands the state that looks closest to the goal. Very fast, but can be fooled by walls.</p>
<div class="kv">Optimal<b>No</b></div><div class="kv">Used in game<b>Medium ghost</b></div></div>
<div class="acard" style="--c:#5ad28c"><div class="t">Priority queue · g + h</div><h3>A*</h3><p>Balances the cost so far (g) with the estimate left (h). With an admissible heuristic it is optimal and explores far less than BFS.</p>
<div class="kv">Optimal<b>Yes</b></div><div class="kv">Used in game<b>Hard ghost, tile hints</b></div></div></div>
""", unsafe_allow_html=True)

st.markdown("##### Watch them side by side")
l1, l2 = st.columns([1, 1])
lab_level = l1.radio("Level", LEVELS, horizontal=True, key="lablevel", index=1)
lab_data = cached_level(lab_level, 7)
lab_room_name = l2.radio("Room", [r["name"] for r in lab_data["rooms"]], horizontal=True, key="labroom")
room = next(r for r in lab_data["rooms"] if r["name"] == lab_room_name)
cols = st.columns(4)
for col, res in zip(cols, room["results"]):
    with col:
        st.markdown(f'<div class="acard" style="--c:{COLORS[res["algorithm"]]};padding:12px"><h3 style="text-align:center;font-size:22px">{res["algorithm"]}</h3>'
                    + (mini_board(room, res, lab_data["theme"]) if room["type"] == "grid" else
                       '<p style="text-align:center">8-puzzle: too many states to draw</p>')
                    + f'<div class="kv">Path length<b>{res["moves"] if res["success"] else "limit"}</b></div>'
                    f'<div class="kv">States explored<b>{res["explored"]}</b></div>'
                    f'<div class="kv">Time<b>{res["time_ms"]} ms</b></div></div>', unsafe_allow_html=True)
st.caption("Yellow: start · Green: exit · Red: states the algorithm explored · Teal: the path it returned.")
frame = pd.DataFrame(room["results"])
q1, q2, q3 = st.columns(3)
for col, field, title in [(q1, "explored", "States explored"), (q2, "moves", "Path length"), (q3, "time_ms", "Time (ms)")]:
    col.altair_chart(alt.Chart(frame).mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5).encode(
        x=alt.X("algorithm:N", sort=ALGORITHMS, title=None), y=alt.Y(f"{field}:Q", title=title),
        color=alt.Color("algorithm:N", scale=alt.Scale(domain=list(COLORS), range=list(COLORS.values())), legend=None),
        tooltip=["algorithm", field]).properties(height=210, title=title), width="stretch")

st.markdown("""<div class="grid g3">
<div class="acard" style="--c:#6fe3ea"><div class="t">Heuristics</div><h3>How "close" is measured</h3>
<div class="kv">Maze<b>Manhattan distance to exit</b></div><div class="kv">Locked room<b>to key + key to exit</b></div>
<div class="kv">Tiles<b>sum of tile distances</b></div><div class="kv">Ancient Seal<b>costliest rune trip left</b></div></div>
<div class="acard" style="--c:#6fe3ea"><div class="t">State design</div><h3>What the AI remembers</h3>
<div class="kv">Maze<b>(row, col)</b></div><div class="kv">Locked room<b>(row, col, has_key)</b></div>
<div class="kv">Tiles<b>tuple of 9 numbers</b></div><div class="kv">Ancient Seal<b>(row, col, rune bits)</b></div></div>
<div class="acard" style="--c:#6fe3ea"><div class="t">Game AI</div><h3>The hunting ghost</h3>
<div class="kv">Easy<b>random wandering</b></div><div class="kv">Medium<b>Greedy chase</b></div>
<div class="kv">Hard<b>A* chase</b></div><div class="kv">Hints<b>shortest route from now</b></div></div></div>""", unsafe_allow_html=True)

# ---------------------------------------------------------------- levels
section("levels", "Three Difficulty Levels", "The levels differ in AI behaviour, search space and constraints, not just in labels.")
rows = [("Maze size", lambda s: f"{s['size']} × {s['size']}"), ("Extra openings (loops)", lambda s: s["openings"]),
        ("Tile scramble moves", lambda s: s["scramble"]), ("Ghost brain", lambda s: s["ghost"]),
        ("Ghost speed", lambda s: f"every {s['ghost_every']} moves, or {s['idle']} s idle"),
        ("Time per room", lambda s: f"{s['seconds']} s"), ("Move limit", lambda s: f"{s['budget']} × shortest path"),
        ("Lives", lambda s: s["lives"]), ("Hints", lambda s: s["hints"])]
head = "".join(f"<th>{lv}</th>" for lv in LEVELS)
body = "".join(f"<tr><td><b>{n}</b></td>" + "".join(f"<td>{f(SETTINGS[lv])}</td>" for lv in LEVELS) + "</tr>" for n, f in rows)
st.markdown(f'<table class="rt"><tr><th>Feature</th>{head}</tr>{body}</table>'
            '<p style="color:#a79fc4;margin-top:8px">Clear Easy to unlock Medium, and Medium to unlock Hard.</p>', unsafe_allow_html=True)

# ---------------------------------------------------------------- results
section("results", "Algorithm Benchmark", "Every algorithm solves the same 20 random puzzles per room and level. Press the button to run it live.")
if st.button("▶ Run the benchmark now"):
    st.session_state.bench = cached_benchmark()
if "bench" in st.session_state:
    df = pd.DataFrame(st.session_state.bench)
    f1, f2 = st.columns(2)
    blevel = f1.radio("Level", LEVELS, horizontal=True, key="blv", index=2)
    metric = f2.radio("Metric", ["Avg states explored", "Avg moves", "Avg time (ms)"], horizontal=True, key="bm")
    view = df[df["Level"] == blevel]
    st.altair_chart(alt.Chart(view).mark_bar().encode(
        x=alt.X("Algorithm:N", sort=ALGORITHMS, title=None), y=alt.Y(f"{metric}:Q", scale=alt.Scale(type="symlog")),
        column=alt.Column("Room:N", title=None, sort=list(dict.fromkeys(view["Room"]))),
        color=alt.Color("Algorithm:N", scale=alt.Scale(domain=list(COLORS), range=list(COLORS.values())), legend=None),
        tooltip=["Room", "Algorithm", metric]).properties(width=200, height=240), width="content")
    st.dataframe(view.drop(columns="Level"), width="stretch", hide_index=True)
    st.markdown("**What to notice:** BFS and A\\* always return the same (shortest) length, but A\\* explores far fewer states. "
                "Greedy explores the fewest but is not always shortest. DFS can return very long paths, especially on the tiles puzzle.")

# ---------------------------------------------------------------- testing
section("tests", "Testing", "Automated checks run on the real game code. Press the button to run them now.")
if st.button("▶ Run all tests now"):
    with st.spinner("Running tests..."):
        st.session_state.tests = run_checks()
if "tests" in st.session_state:
    t = pd.DataFrame(st.session_state.tests)
    passed = int((t["Result"] == "PASS").sum())
    m1, m2, m3 = st.columns(3)
    m1.metric("Tests run", len(t))
    m2.metric("Passed", passed)
    m3.metric("Failed", len(t) - passed)
    if passed == len(t):
        st.success("All tests passed.")
    summary = t.groupby("Group").agg(Tests=("Test", "count"), Passed=("Result", lambda s: int((s == "PASS").sum()))).reset_index()
    st.dataframe(summary, width="stretch", hide_index=True)
    with st.expander("Show every test"):
        st.dataframe(t, width="stretch", hide_index=True)

# ---------------------------------------------------------------- rubric
section("rubric", "Requirements Checklist", "Where each requirement of the assignment is met.")
req = [("Playable game with rules, restart and end condition", "Four rooms, lives, time and move limits, restart, win and game-over screens", "web_game.html, main.py"),
       ("Three meaningfully different levels", "Maze size, ghost brain, speed, time, move limit, lives, hints", "data/difficulty_settings.py"),
       ("AI search algorithms (BFS, DFS, A*, Greedy)", "One file each, common result format, same puzzle for all", "ai_engine/"),
       ("Meaningful AI use, not just included", "Ghost chase, hints, Solve with AI, comparison, move budget", "mansion/ghost.py, core/level_manager.py"),
       ("Interactive experience", "Arrow-key play, animated algorithm exploration, mouse buttons", "interface/, web_game.html"),
       ("Testing with scenarios and results", "Automated tests on every level, room and algorithm", "tests/, web_checks.py"),
       ("Organised, commented code", "Layered packages: engine, puzzles, core, interface, analytics", "whole project"),
       ("Python platform", "Python for all logic and Streamlit; Pygame for the desktop version", "*.py")]
st.markdown('<table class="rt"><tr><th>Requirement</th><th>How it is met</th><th>Where</th></tr>' +
            "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td><code>{c}</code></td></tr>" for a, b, c in req) + "</table>",
            unsafe_allow_html=True)
with st.expander("Project structure"):
    st.code("""HauntedMansion/
  main.py              desktop game (Pygame)
  streamlit_app.py     this presentation page
  web_game.html        the game that runs in the browser
  web_data.py          builds puzzles and runs the algorithms for the browser game
  ai_engine/           bfs.py  dfs.py  greedy.py  astar.py  search_runner.py
  puzzles/             maze, locked room, sliding tiles, Ancient Seal, generator
  core/                level_manager.py (rules)  progress.py
  mansion/ghost.py     the hunting ghost
  data/                difficulty_settings.py
  interface/           Pygame screens and artwork drawn in code
  analytics/           benchmark.py
  tests/               automated tests""", language="text")
st.markdown(f'<div class="foot">{info.TITLE} · {info.COURSE} · {info.UNIVERSITY}</div>', unsafe_allow_html=True)
