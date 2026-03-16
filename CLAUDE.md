# ArchiClaw

Python backend for floorplan generation using ezdxf (DXF output) and Shapely (geometry), served via FastAPI.

## Commands

- `uv sync` — install dependencies
- `uv run pytest` — run tests
- `uv run ruff check src/ tests/` — lint
- `uv run ruff format src/ tests/` — format
- `uv run python -m archiclaude` — start server on port 8000

## Architecture

- `src/archiclaude/floorplan.py` — core module: Wall, Room, Door, Floorplan classes
- `src/archiclaude/web/app.py` — FastAPI API endpoints
- Shapely handles geometric modeling (polygons, intersections)
- ezdxf handles DXF output with layers: WALLS, ROOMS, DOORS, DIMENSIONS, LABELS

## Frontend

The frontend is a separate project at `../archiclaude-frontend/`.
API proxy during development: frontend Vite dev server proxies `/api` to `http://127.0.0.1:8000`.
