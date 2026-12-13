# Treasure Hunt AI

A top-down pixel-art treasure-hunting game in which **classical AI search algorithms** genuinely control
the pathfinding. Walk the explorer yourself, or ask the AI to search, then watch every explored tile and the
final route being animated. Built for an Introduction to AI course.

## Objective
Reach the treasure chest (bottom-right) from the flag (top-left) through five increasingly difficult levels.
Fences, trees and rocks block you. Terrain costs: **grass 1, bridge 1, mud 3, water 5**. Cheaper routes score higher.

## Installation and run
```bash
pip install -r requirements.txt     # pygame, numpy, matplotlib (pytest for tests)
python main.py
```
Python 3.11+ recommended. No asset files are needed: sprites are drawn in code and sound is synthesised.
If no audio device exists the game runs silently.

## Controls
| Key | Action |
|---|---|
| Arrows / WASD | Move |
| Space | Run the selected AI search (animated) |
| Enter | Auto-walk the AI path |
| Tab or 1-6 | Choose algorithm |
| P | Pause / resume |
| X | Skip animation |
| R | Restart level |
| N | Next level (after the treasure is found) |
| C | Algorithm laboratory |
| M, - / = | Mute, volume |
| F11 | Fullscreen |
| Esc | Back to menu |

## The five levels
| # | Name | Size | Algorithm(s) | Idea |
|---|---|---|---|---|
| 1 | The Training Grounds | 8x8 | BFS | Uniform cost: fewest steps is optimal |
| 2 | The Woodland Labyrinth | 11x11 | DFS | Deep exploration and backtracking in a maze |
| 3 | The Swamp Crossing | 13x13 | UCS | River with bridges, mud, water: cheapest is not shortest |
| 4 | The Forgotten Fortress | 16x16 | Dijkstra + Greedy | Cost-based vs heuristic-based search |
| 5 | The Dragon's Citadel | 21x21 | A* + all others | Cost so far + estimate to go |

## The six algorithms (all implemented from scratch in `algorithms/`)
- **BFS**: FIFO queue; fewest steps on uniform cost; not cost-optimal on weighted terrain.
- **DFS**: LIFO stack; finds a path, not the best one.
- **UCS**: priority queue on g(n); optimal for non-negative costs.
- **Dijkstra**: distance and parent maps; in full-map mode it settles every reachable tile.
- **Greedy Best-First**: priority h(n) only (Manhattan distance); fast, not optimal.
- **A\***: f(n) = g(n) + h(n) with Manhattan distance, admissible because the cheapest step costs 1.

Every algorithm returns a `SearchResult` (`path`, `explored_nodes`, `nodes_expanded`, `total_cost`,
`path_length`, `execution_time_ms`, `success`, `algorithm_name`).

## Scoring
`Par = optimal cost (A*)`, `Efficiency = Par / max(Player cost, Par)`,
`Score = 1000 x Efficiency - 100 x Hints Used` (minimum 0). Each distinct algorithm you run on a level counts as one hint.

## Algorithm laboratory
Menu -> Algorithm Laboratory, or press C in a level (uses that level's exact map). It runs all six algorithms on
the **same grid** and shows success, nodes expanded, cost, steps, runtime and optimality, plus Matplotlib bar charts.
"Average over N" generates N fresh maps, runs all six on each, and averages the real measurements.
All numbers come from live executions; nothing is hard-coded.

## Architecture
```
main.py  config.py
core/        terrain  grid  level  level_builder  game_state  scoring
algorithms/  base  heuristics  bfs  dfs  ucs  dijkstra  greedy  astar  registry
generation/  map_generator  maze_generator  solvability
ui/          app  menu  game_screen  hud  renderer  animator  sprites
             comparison_screen  compare_chart  victory_screen
utils/       colors  helpers  sound
tests/       one file per algorithm + map generation + scoring + UI smoke test
```
Algorithms and game logic never import Pygame, so they can be tested on their own.
Maps are generated procedurally (scattered obstacles, river and bridges, recursive-backtracker mazes with loops),
and each is verified with a BFS solvability check (max 100 attempts, then an open fallback map).

## Testing
```bash
python -m pytest -q
```
Covers each algorithm (valid paths, walls, unreachable goals, weighted costs), agreement of UCS/Dijkstra/A* on
random weighted maps, BFS minimising steps but not cost, map solvability for all five levels, scoring, and a
headless run that auto-walks all five levels.

## Limitations
Four-directional movement, static maps, and a single start/goal per level.
