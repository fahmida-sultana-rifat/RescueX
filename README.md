# RescueX

RescueX is a 16 x 16 grid strategy game built with Python and Pygame. Play as the human-controlled Team B and compete against an AI-controlled Team A to secure randomly placed targets. The board includes walls, hazards, scores, turn limits, and keyboard or mouse controls.

## Features

- Human versus AI gameplay
- Randomly generated target locations
- Procedurally shaped wall layouts
- BFS-based shortest-path navigation
- AI target selection using minimax with alpha-beta pruning
- Strategic AI hazard placement
- One-use hazards with score penalties
- Keyboard and clickable on-screen controls
- Real-time Pygame status and score display

## Tech Stack

- **Language:** Python
- **Game interface:** Pygame
- **Pathfinding:** Breadth-first search
- **AI:** Minimax with alpha-beta pruning

## Project Structure

```text
.
├── module2_game_state.py          # Game state, scores, movement, targets, and hazards
├── module3_pathfinding_bfs.py     # BFS shortest-path implementation
├── module4_minimax.py             # AI target selection and minimax logic
├── module5_action_executor.py     # AI action execution helpers
├── module6_state_update_display.py # Pygame rendering and state updates
└── run_and_test_modules.py        # Main game entry point
```

## Getting Started

### Prerequisites

- Python 3.10 or newer
- PIP

### Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/fahmida-sultana-rifat/RescueX.git
   cd RescueX
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   ```

   On macOS or Linux:

   ```bash
   source .venv/bin/activate
   ```

   On Windows:

   ```bash
   .venv\Scripts\activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

### Run the Game

```bash
python run_and_test_modules.py
```

## Controls

| Action | Keyboard | Mouse |
| --- | --- | --- |
| Move | Arrow keys | Direction buttons |
| Secure target | Space | Secure button |
| Place a hazard | H | Hazard button, then select a board cell |
| Cancel hazard placement | T | Cancel Hazard button |

## How to Play

1. Move Team B across open cells to reach targets.
2. Secure a target by reaching its cell or pressing the Secure button while on it.
3. Secure as many targets as possible before all targets are collected.
4. Place hazards on valid open cells to interfere with the AI.
5. Crossing an enemy hazard removes points from the team that crosses it.
6. The team with the higher score wins.
