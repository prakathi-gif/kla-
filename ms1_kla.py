
import glob
import json
import math
import os

folder_path = "/home/cslinux/Downloads/kla"
output_path = os.path.join(folder_path, "Milestone1_output.json")

json_files = [
    f for f in glob.glob(os.path.join(folder_path, "**", "*.json"), recursive=True)
    if not f.endswith("Milestone1_output.json")
]

if not json_files:
    raise FileNotFoundError(f"No input JSON file found inside {folder_path}")

input_path = json_files[0]

with open(input_path, "r", encoding="utf-8") as infile:
    test_cases = json.load(infile)


def point_in_hex(px, py, cx, cy, r):
    """Exact point-in-flat-topped-hexagon test."""
    dx = abs(px - cx)
    dy = abs(py - cy)
    if dx > r or dy > (math.sqrt(3) / 2) * r:
        return False
    return (math.sqrt(3) * dx + dy) <= math.sqrt(3) * r


def hex_intersects_rect(cx, cy, r, x_min, y_min, x_max, y_max):
    """Exact intersection check between a flat-topped hexagon and an axis-aligned rectangle."""
    half_h = (math.sqrt(3) / 2) * r

    if cx + r < x_min or cx - r > x_max or cy + half_h < y_min or cy - half_h > y_max:
        return False

    # 2. Check if hexagon center or any of its 6 vertices are inside the rectangle
    hex_points = [(cx, cy)]
    for k in range(6):
        angle = math.radians(60 * k)  
        hex_points.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))

    for hx, hy in hex_points:
        if x_min <= hx <= x_max and y_min <= hy <= y_max:
            return True

    # 3. Check if any of the 4 rectangle corners are inside the hexagon
    rect_corners = [
        (x_min, y_min), (x_max, y_min),
        (x_min, y_max), (x_max, y_max)
    ]
    for rx, ry in rect_corners:
        if point_in_hex(rx, ry, cx, cy, r):
            return True

    # 4. Check if rectangle slices straight through the hexagon without containing vertices
    if x_min <= cx <= x_max and (y_min <= cy + half_h and y_max >= cy - half_h):
        return True
    if y_min <= cy <= y_max and (x_min <= cx + r and x_max >= cx - r):
        return True

    return False


def get_centers_for_area(area, r, dx, dy, origin_x, origin_y):
    x_min, y_min, width, height = area
    x_max = x_min + width
    y_max = y_min + height

    centers = []

    col_start = math.floor((x_min - r - origin_x) / dx)
    col_end = math.ceil((x_max + r - origin_x) / dx)

    for col in range(col_start, col_end + 1):
        cx = origin_x + col * dx
        col_y_offset = (dy / 2) if (col % 2 != 0) else 0

        row_start = math.floor((y_min - dy - origin_y - col_y_offset) / dy)
        row_end = math.ceil((y_max + dy - origin_y - col_y_offset) / dy)

        for row in range(row_start, row_end + 1):
            cy = origin_y + row * dy + col_y_offset

            if hex_intersects_rect(cx, cy, r, x_min, y_min, x_max, y_max):
                centers.append([round(cx, 6), round(cy, 6)])

    return centers


all_outputs = []

for case in test_cases:
    side = case.get("side")
    stage_error = case.get("stage_error", 0)
    care_areas = case.get("care_areas", [])

    effective_side = side - stage_error
    dx = 1.5 * effective_side
    dy = math.sqrt(3) * effective_side

    # Anchor the grid to the global minimum corner across all care_areas
    if care_areas:
        origin_x = min(a[0] for a in care_areas)
        origin_y = min(a[1] for a in care_areas)
    else:
        origin_x, origin_y = 0.0, 0.0

    seen = set()
    hexagon_centers = []

    for area in care_areas:
        for pt in get_centers_for_area(area, effective_side, dx, dy, origin_x, origin_y):
            coord = tuple(pt)
            if coord not in seen:
                seen.add(coord)
                hexagon_centers.append(pt)

    all_outputs.append(hexagon_centers)

with open(output_path, "w", encoding="utf-8") as outfile:
    json.dump(all_outputs, outfile, indent=4)

print(f"Saved {len(all_outputs)} test cases to {output_path}")

