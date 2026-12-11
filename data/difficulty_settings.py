"""Everything that makes the three levels different."""
LEVELS = ["Easy", "Medium", "Hard"]

SETTINGS = {
    # ghost_every: the ghost steps once per this many player moves
    # idle: seconds you may stand still before the ghost steps anyway
    "Easy":   dict(size=9,  openings=8,  scramble=10, budget=2.2, lives=3,
                   hints=3, seconds=150,  ghost="Random", ghost_every=2, idle=2.5,
                   tag="Beginner", about="Small maze, wandering ghost"),
    "Medium": dict(size=13, openings=18, scramble=22, budget=1.6, lives=3,
                   hints=2, seconds=120,  ghost="Greedy", ghost_every=3, idle=1.7,
                   tag="Intermediate", about="Bigger maze, fast Greedy ghost"),
    "Hard":   dict(size=17, openings=34, scramble=34, budget=1.4, lives=3,
                   hints=1, seconds=100,  ghost="A*",     ghost_every=2, idle=1.0,
                   tag="Advanced", about="Largest maze, fast A* ghost"),
}
