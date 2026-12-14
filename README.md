# Neon Hunt — Minimax & Alpha-Beta AI Agent

An Artificial Intelligence course project (*Fundamentals and Applications of Artificial Intelligence*, University of Isfahan) implementing an adversarial game-playing agent for **Neon Hunt**—a turn-based pursuit-evasion grid game where a **Hacker (Player)** must outmaneuver a **Cyber Beast (Monster)** across multiple difficulty tiers (`Easy`, `Normal`, `Hard`, and `Boss`) to reach the exit.

## Key Algorithmic Features

- **Threat-Aware Dijkstra Routing (`smart_distance`):** Replaces naive shortest-path distance with a weighted Dijkstra search (`heapq`) that dynamically inflates movement costs around the Monster's Manhattan radius (distance `0 → 9999`, `1 → 100`, `2 → 20`, safe cells `→ 1`), steering the agent safely around threats while progressing toward the exit.
- **Multi-Factor Heuristic Evaluation (`evaluate`):** Scores non-terminal states by combining:
  - Threat-aware distance to the exit (`smart_distance`)
  - Monster proximity safety thresholds via BFS distance (`d_monster <= 1` heavy danger penalty; controlled spacing bonus at distance `2–3`)
  - Local mobility / available escape routes (`escape_routes`)
  - Turn-adjusted terminal scores (`±100,000` adjusted by turn count to favor faster wins and delay losses)
  - Recent-position revisit penalties
- **Depth-Limited Minimax & Alpha-Beta Pruning:** Implements both `minimax` and `alpha_beta` from the Player's perspective with identical move evaluations while pruning redundant branches and logging `states_explored` and `pruned_branches`.
- **Dual Anti-Loop Protection:**
  - **In-Tree Cycle Avoidance:** Tracks the Player's visited path (`p_path`) along each search branch and heavily penalizes revisiting cells (`-50,000`).
  - **Live Sliding History:** Maintains a 10-turn sliding window (`_ACTUAL_GAME_HISTORY`) to discourage back-and-forth oscillation during gameplay, resetting automatically on level restarts.
- **Immediate Win Detection (`choose_player_move`):** Short-circuits search whenever a 1-ply winning move to the exit is immediately available.
- **Technical Report:** Full heuristic design, depth comparisons, and gameplay evaluation across all difficulty levels are documented in [`Report.pdf`](./Report.pdf).

## Project Structure

- `neon_hunt/ai/student_player_ai.py` — Core Player AI implementation (`smart_distance`, `evaluate`, `minimax`, `alpha_beta`, `choose_player_move`).
- `neon_hunt/ai/instructor_monster_ai.py` & `student_support.py` — Opponent Monster AI (4 difficulty levels) and state transition utilities.
- `neon_hunt/` — Game engine, grid state representation, level definitions, assets, and interactive GUI (`app.py`, `engine.py`, `state.py`, `levels.py`, `config.py`).
- `main.py` & `run_windows.bat` — Application entry point and Windows launcher script.
- `docs/` — Game specification and student guide.
- `Report.pdf` — Final project analysis and experimental results report.

## Team Project & Contributions

Developed collaboratively in a 2-person team using a pair-programming workflow (jointly responsible for designing the threat-aware heuristic, implementing Minimax and Alpha-Beta pruning, adding dual anti-loop logic, testing across Easy–Boss levels, and authoring the final report).

## Usage

Requires **Python 3**.

1. Run the game from the project root:

```bash
python main.py
```

*(On Windows, you can also double-click `run_windows.bat`.)*

2. In the **Escape Scanner** panel, set **Player** to **`Student AI`**, toggle **Alpha-Beta**, adjust the search **Depth** and **Monster** difficulty, and click **STEP**, **ROUND**, or **AUTO** to watch the agent play.
