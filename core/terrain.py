EMPTY, WALL, MUD, WATER, BRIDGE = 0, 1, 2, 3, 4

# Cost of ENTERING a tile. Walls are impassable, so they have no cost.
TERRAIN_COST = {EMPTY: 1, MUD: 3, WATER: 5, BRIDGE: 1}
TERRAIN_NAME = {EMPTY: "Grass", WALL: "Wall", MUD: "Mud", WATER: "Water", BRIDGE: "Bridge"}
MIN_STEP_COST = 1   # keeps the Manhattan heuristic admissible
