"""Core floorplan generation using ezdxf."""

import ezdxf
from ezdxf.document import Drawing
from ezdxf.layouts import Modelspace
from shapely.geometry import Polygon, box


class Wall:
    """A wall segment defined by start/end points and thickness."""

    def __init__(
        self,
        start: tuple[float, float],
        end: tuple[float, float],
        thickness: float = 0.15,
    ):
        self.start = start
        self.end = end
        self.thickness = thickness

    def as_polygon(self) -> Polygon:
        """Return wall geometry as a Shapely polygon."""
        sx, sy = self.start
        ex, ey = self.end
        dx = ex - sx
        dy = ey - sy
        length = (dx**2 + dy**2) ** 0.5
        if length == 0:
            return Polygon()
        nx = -dy / length * self.thickness / 2
        ny = dx / length * self.thickness / 2
        return Polygon([
            (sx + nx, sy + ny),
            (ex + nx, ey + ny),
            (ex - nx, ey - ny),
            (sx - nx, sy - ny),
        ])


class Room:
    """A room defined by origin, dimensions, and a name."""

    def __init__(
        self,
        name: str,
        x: float,
        y: float,
        width: float,
        height: float,
    ):
        self.name = name
        self.x = x
        self.y = y
        self.width = width
        self.height = height

    def as_polygon(self) -> Polygon:
        """Return room geometry as a Shapely polygon."""
        return box(self.x, self.y, self.x + self.width, self.y + self.height)

    @property
    def corners(self) -> list[tuple[float, float]]:
        return [
            (self.x, self.y),
            (self.x + self.width, self.y),
            (self.x + self.width, self.y + self.height),
            (self.x, self.y + self.height),
        ]

    @property
    def center(self) -> tuple[float, float]:
        return (self.x + self.width / 2, self.y + self.height / 2)


class Door:
    """A door placed on a wall at a given position."""

    def __init__(self, position: tuple[float, float], width: float = 0.9, angle: float = 0):
        self.position = position
        self.width = width
        self.angle = angle


class Floorplan:
    """Builds a 2D floorplan and exports it as DXF."""

    LAYER_WALLS = "WALLS"
    LAYER_ROOMS = "ROOMS"
    LAYER_DOORS = "DOORS"
    LAYER_DIMENSIONS = "DIMENSIONS"
    LAYER_LABELS = "LABELS"

    def __init__(self):
        self.rooms: list[Room] = []
        self.walls: list[Wall] = []
        self.doors: list[Door] = []
        self.doc: Drawing = ezdxf.new(dxfversion="R2010")
        self._setup_layers()

    def _setup_layers(self) -> None:
        self.doc.layers.add(self.LAYER_WALLS, color=7)
        self.doc.layers.add(self.LAYER_ROOMS, color=1)
        self.doc.layers.add(self.LAYER_DOORS, color=3)
        self.doc.layers.add(self.LAYER_DIMENSIONS, color=2)
        self.doc.layers.add(self.LAYER_LABELS, color=5)

    def add_room(
        self, name: str, x: float, y: float, width: float, height: float
    ) -> Room:
        room = Room(name, x, y, width, height)
        self.rooms.append(room)
        return room

    def add_wall(
        self,
        start: tuple[float, float],
        end: tuple[float, float],
        thickness: float = 0.15,
    ) -> Wall:
        wall = Wall(start, end, thickness)
        self.walls.append(wall)
        return wall

    def add_door(
        self,
        position: tuple[float, float],
        width: float = 0.9,
        angle: float = 0,
    ) -> Door:
        door = Door(position, width, angle)
        self.doors.append(door)
        return door

    def generate_walls_from_rooms(self) -> None:
        """Auto-generate walls from room boundaries."""
        for room in self.rooms:
            corners = room.corners
            for i in range(len(corners)):
                start = corners[i]
                end = corners[(i + 1) % len(corners)]
                self.add_wall(start, end)

    def _draw_walls(self, msp: Modelspace) -> None:
        for wall in self.walls:
            poly = wall.as_polygon()
            if poly.is_empty:
                continue
            coords = list(poly.exterior.coords)
            msp.add_lwpolyline(coords, close=True, dxfattribs={"layer": self.LAYER_WALLS})

    def _draw_rooms(self, msp: Modelspace) -> None:
        for room in self.rooms:
            corners = room.corners
            msp.add_lwpolyline(
                corners, close=True, dxfattribs={"layer": self.LAYER_ROOMS}
            )
            cx, cy = room.center
            msp.add_text(
                room.name,
                height=0.2,
                dxfattribs={"layer": self.LAYER_LABELS},
            ).set_placement((cx, cy))

    def _draw_doors(self, msp: Modelspace) -> None:
        import math

        for door in self.doors:
            px, py = door.position
            r = door.width
            start_angle = door.angle
            end_angle = door.angle + 90
            msp.add_arc(
                center=(px, py),
                radius=r,
                start_angle=start_angle,
                end_angle=end_angle,
                dxfattribs={"layer": self.LAYER_DOORS},
            )
            rad = math.radians(start_angle)
            msp.add_line(
                (px, py),
                (px + r * math.cos(rad), py + r * math.sin(rad)),
                dxfattribs={"layer": self.LAYER_DOORS},
            )

    def _draw_dimensions(self, msp: Modelspace) -> None:
        offset = 0.4
        tick = 0.15
        for room in self.rooms:
            x, y = room.x, room.y
            w, h = room.width, room.height
            attribs = {"layer": self.LAYER_DIMENSIONS}

            # Horizontal dimension below room
            dy = y - offset
            msp.add_line((x, dy), (x + w, dy), dxfattribs=attribs)
            msp.add_line((x, dy - tick), (x, dy + tick), dxfattribs=attribs)
            msp.add_line((x + w, dy - tick), (x + w, dy + tick), dxfattribs=attribs)
            msp.add_text(
                f"{w:.1f}",
                height=0.15,
                dxfattribs={"layer": self.LAYER_DIMENSIONS},
            ).set_placement((x + w / 2, dy - 0.05))

            # Vertical dimension left of room
            dx = x - offset
            msp.add_line((dx, y), (dx, y + h), dxfattribs=attribs)
            msp.add_line((dx - tick, y), (dx + tick, y), dxfattribs=attribs)
            msp.add_line((dx - tick, y + h), (dx + tick, y + h), dxfattribs=attribs)
            msp.add_text(
                f"{h:.1f}",
                height=0.15,
                dxfattribs={"layer": self.LAYER_DIMENSIONS},
            ).set_placement((dx - 0.05, y + h / 2))

    def build(self) -> Drawing:
        msp = self.doc.modelspace()
        self._draw_rooms(msp)
        self._draw_walls(msp)
        self._draw_doors(msp)
        self._draw_dimensions(msp)
        return self.doc

    def save(self, filepath: str) -> None:
        self.build()
        self.doc.saveas(filepath)
