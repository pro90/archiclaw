"""Generate a 100m² single-floor family house."""

from archiclaude.floorplan import Floorplan

# Layout: 10m x 10m = 100m²
#
# y
# 10 +-------+------+------+-----+
#    |       |      |      |     |
#    |Master | Kid1 | Kid2 |Bath |
#    | 3.5x4 | 2.5x4| 2.5x4|1.5x4|
#    | 14m²  | 10m² | 10m² | 6m²|
#  6 +-------+------+------+-----+
#    |        Hallway 10x1        |
#  5 +----------------------------+
#    |              |              |
#    | Living Room  |   Kitchen    |
#    |   6x5=30m²  |   4x5=20m²  |
#    |              |              |
#  0 +--------------+--------------+
#    0             6              10

fp = Floorplan()

# --- Rooms ---
living = fp.add_room("Living Room", 0, 0, 6, 5)        # 30 m²
kitchen = fp.add_room("Kitchen", 6, 0, 4, 5)            # 20 m²
hallway = fp.add_room("Hallway", 0, 5, 10, 1)           # 10 m²
master = fp.add_room("Master Bedroom", 0, 6, 3.5, 4)    # 14 m²
kid1 = fp.add_room("Kids Room 1", 3.5, 6, 2.5, 4)      # 10 m²
kid2 = fp.add_room("Kids Room 2", 6, 6, 2.5, 4)        # 10 m²
bathroom = fp.add_room("Bathroom", 8.5, 6, 1.5, 4)      #  6 m²

total = sum(r.width * r.height for r in fp.rooms)
print(f"Total area: {total} m²")

# --- Walls (outer + inner) ---
fp.generate_walls_from_rooms()

# --- Doors ---
# Entry door on south wall of living room
fp.add_door((3, 0), width=1.0, angle=0)

# Living room → hallway
fp.add_door((3, 5), width=0.9, angle=0)

# Kitchen → hallway
fp.add_door((8, 5), width=0.9, angle=0)

# Hallway → master bedroom
fp.add_door((1.75, 6), width=0.9, angle=0)

# Hallway → kids room 1
fp.add_door((4.75, 6), width=0.9, angle=0)

# Hallway → kids room 2
fp.add_door((7.25, 6), width=0.9, angle=0)

# Hallway → bathroom
fp.add_door((9.25, 6), width=0.8, angle=0)

output = "output/family_house.dxf"

import os
os.makedirs("output", exist_ok=True)

fp.save(output)
print(f"Saved to {output}")
