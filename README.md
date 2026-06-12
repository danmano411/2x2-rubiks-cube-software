# 2x2 Rubik's Cube Solver

Developed a 2×2 Rubik's Cube solver in CMU CS Academy using bidirectional breadth-first search to efficiently find solution paths. Designed a visual interface that animates rotations and allows users to input any scrambled cube state and step through the solve sequence move by move.

## Credits

The solving algorithm, cube state logic, and visual interface in `solving_software.py` were written entirely by Dan Mano as a CMU CS Academy final project.

Claude (Anthropic) assisted with the local development setup only — configuring the `uv` project, installing `cmu-graphics` from PyPI, wiring up the entry point, and writing this README — so the project could run outside the CMU CS Academy platform in VS Code.

## Prerequisites

- **Python 3.12+**
- **[uv](https://docs.astral.sh/uv/getting-started/installation/)** — fast Python package and project manager

To install uv if you don't have it:

```powershell
# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
```

## Setup

Clone or download the project, then from the project root run:

```powershell
uv sync
```

This creates a `.venv` virtual environment and installs all dependencies (`cmu-graphics`, `pygame-ce`, `pycairo`) automatically.

## Running the App

```powershell
uv run python solving_software.py
```

A window will open showing the solved cube state to start.

## Controls

### Line View (default — step through the solution)

| Key | Action |
|-----|--------|
| `→` | Advance to the next move |
| `←` | Go back to the previous move |
| `f` | Flip the cube (toggle Front/Right view ↔ Left/Back view) |
| `n` | Open the scramble editor to enter a new cube state |

### Edit View (enter a scrambled state)

| Key | Action |
|-----|--------|
| `→` / `←` | Cycle through the 6 faces (Front, Right, Back, Left, Top, Bottom) |
| `1` `2` `3` `4` | Select a tile on the current face (Top-Left, Top-Right, Bottom-Right, Bottom-Left) |
| `↑` / `↓` | Change the selected tile's color (cycles through 6 colors) |
| `s` | Save and run the solver — returns to Line View with the solution |

### Color Key

| Number | Color |
|--------|-------|
| 1 | Green |
| 2 | Pink |
| 3 | White |
| 4 | Blue |
| 5 | Orange |
| 6 | Yellow |

## Cube Orientation Convention

The top-left corner piece **must** always be the Green-Pink-White piece:
- **Green** facing front
- **Pink** facing up
- **White** facing left

Faces are read in order: **Front, Right, Back, Left, Top, Bottom**, each with 4 tiles read counter-clockwise from the top-right.

## How It Works

The solver uses **bidirectional BFS** — two simultaneous breadth-first searches expanding from the scrambled state and the solved state until they meet in the middle. This dramatically reduces the search space compared to a single-direction BFS and fits within Python's memory limits for a 2x2 cube.

Three move types are explored: R (right face down), D (bottom face right), and B (back face clockwise), each applied 1, 2, or 3 times.

## Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `cmu-graphics` | ≥1.1.48 | Graphics framework (polygons, labels, event loop) |
| `pygame-ce` | ≥2.5.7 | Rendering backend for cmu-graphics |
| `pycairo` | ≥1.29.0 | 2D graphics backend |
