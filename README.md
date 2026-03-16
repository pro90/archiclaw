# ArchiClaw

Python backend for generating 2D floorplans from textual descriptions, output as DXF.

## Setup

```bash
uv sync
uv run pre-commit install
```

## Usage

```bash
# Start the API server
uv run python -m archiclaude
```

```python
from archiclaude.floorplan import Floorplan

fp = Floorplan()
fp.add_room("Living Room", 0, 0, 5, 4)
fp.add_room("Kitchen", 5, 0, 3, 4)
fp.generate_walls_from_rooms()
fp.add_door((5, 1), width=0.9, angle=0)
fp.save("output.dxf")
```

## Tests

```bash
uv run pytest
```
