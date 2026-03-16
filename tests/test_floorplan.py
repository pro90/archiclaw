"""Tests for floorplan generation."""

import os
import tempfile

import ezdxf

from archiclaude.floorplan import Door, Floorplan, Room, Wall


class TestWall:
    def test_wall_polygon(self):
        wall = Wall((0, 0), (4, 0), thickness=0.2)
        poly = wall.as_polygon()
        assert not poly.is_empty
        assert poly.area > 0

    def test_zero_length_wall(self):
        wall = Wall((0, 0), (0, 0))
        poly = wall.as_polygon()
        assert poly.is_empty


class TestRoom:
    def test_room_polygon(self):
        room = Room("Living", 0, 0, 5, 4)
        poly = room.as_polygon()
        assert poly.area == 20.0

    def test_room_center(self):
        room = Room("Kitchen", 2, 3, 4, 6)
        assert room.center == (4.0, 6.0)

    def test_room_corners(self):
        room = Room("Bedroom", 0, 0, 3, 4)
        assert len(room.corners) == 4


class TestFloorplan:
    def test_add_room(self):
        fp = Floorplan()
        room = fp.add_room("Test", 0, 0, 5, 4)
        assert len(fp.rooms) == 1
        assert room.name == "Test"

    def test_add_wall(self):
        fp = Floorplan()
        wall = fp.add_wall((0, 0), (5, 0))
        assert len(fp.walls) == 1
        assert wall.thickness == 0.15

    def test_add_door(self):
        fp = Floorplan()
        door = fp.add_door((2, 0), width=0.9)
        assert len(fp.doors) == 1
        assert door.width == 0.9

    def test_generate_walls_from_rooms(self):
        fp = Floorplan()
        fp.add_room("Room", 0, 0, 4, 3)
        fp.generate_walls_from_rooms()
        assert len(fp.walls) == 4

    def test_build_produces_valid_dxf(self):
        fp = Floorplan()
        fp.add_room("Living Room", 0, 0, 5, 4)
        fp.add_room("Kitchen", 5, 0, 3, 4)
        fp.generate_walls_from_rooms()
        fp.add_door((5, 1), width=0.9, angle=0)
        doc = fp.build()
        assert isinstance(doc, ezdxf.document.Drawing)

    def test_save_creates_file(self):
        fp = Floorplan()
        fp.add_room("Bedroom", 0, 0, 4, 3)
        fp.generate_walls_from_rooms()
        with tempfile.NamedTemporaryFile(suffix=".dxf", delete=False) as f:
            filepath = f.name
        try:
            fp.save(filepath)
            assert os.path.exists(filepath)
            doc = ezdxf.readfile(filepath)
            msp = doc.modelspace()
            entities = list(msp)
            assert len(entities) > 0
        finally:
            os.unlink(filepath)
