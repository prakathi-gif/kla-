import json
import math
import os

folder_path = "/home/cslinux/Downloads/kla"
input_path = os.path.join(folder_path, "Milestone2_input.json")
output_path = os.path.join(folder_path, "Milestone2_output.json")

with open(input_path, "r", encoding="utf-8") as infile:
    test_cases = json.load(infile)

print(f"Loaded {len(test_cases)} test cases from: {input_path}")


def point_in_hex(px, py, cx, cy, r):
    dx = abs(px - cx)
    dy = abs(py - cy)
    if dx > r or dy > (math.sqrt(3) / 2.0) * r:
        return False
    return (math.sqrt(3) * dx + dy) <= math.sqrt(3) * r


def segments_intersect(ax, ay, bx, by, cx, cy, dx, dy):
    def ccw(p1x, p1y, p2x, p2y, p3x, p3y):
        return (p3y - p1y) * (p2x - p1x) - (p2y - p1y) * (p3x - p1x)

    d1 = ccw(ax, ay, bx, by, cx, cy)
    d2 = ccw(ax, ay, bx, by, dx, dy)
    d3 = ccw(cx, cy, dx, dy, ax, ay)
    d4 = ccw(cx, cy, dx, dy, bx, by)

    if ((d1 > 0 and d2 < 0) or (d1 < 0 and d2 > 0)) and (
        (d3 > 0 and d4 < 0) or (d3 < 0 and d4 > 0)
    ):
        return True

    def on_segment(px, py, qx, qy, rx, ry):
        return min(px, rx) <= qx <= max(px, rx) and min(py, ry) <= qy <= max(py, ry)

    if d1 == 0 and on_segment(ax, ay, cx, cy, bx, by):
        return True
    if d2 == 0 and on_segment(ax, ay, dx, dy, bx, by):
        return True
    if d3 == 0 and on_segment(cx, cy, ax, ay, dx, dy):
        return True
    if d4 == 0 and on_segment(cx, cy, bx, by, dx, dy):
        return True

    return False


def hex_intersects_rect(cx, cy, r, x_min, y_min, x_max, y_max):
    half_h = (math.sqrt(3) / 2.0) * r

    if cx + r < x_min or cx - r > x_max or cy + half_h < y_min or cy - half_h > y_max:
        return False

    if x_min <= cx <= x_max and y_min <= cy <= y_max:
        return True

    hex_vertices = [
        (cx + r * math.cos(math.radians(60 * k)), cy + r * math.sin(math.radians(60 * k)))
        for k in range(6)
    ]
    for hx, hy in hex_vertices:
        if x_min <= hx <= x_max and y_min <= hy <= y_max:
            return True

    rect_corners = [
        (x_min, y_min),
        (x_max, y_min),
        (x_max, y_max),
        (x_min, y_max),
    ]
    for rx, ry in rect_corners:
        if point_in_hex(rx, ry, cx, cy, r):
            return True

    hex_edges = [(hex_vertices[i], hex_vertices[(i + 1) % 6]) for i in range(6)]
    rect_edges = [(rect_corners[i], rect_corners[(i + 1) % 4]) for i in range(4)]

    for (hx1, hy1), (hx2, hy2) in hex_edges:
        for (rx1, ry1), (rx2, ry2) in rect_edges:
            if segments_intersect(hx1, hy1, hx2, hy2, rx1, ry1, rx2, ry2):
                return True

    return False


def get_centers_for_area(area, r_eff, dx, dy, origin_x, origin_y):
    x_min, y_min, width, height = area
    x_max = x_min + width
    y_max = y_min + height
    half_h = (math.sqrt(3) / 2.0) * r_eff

    centers = []

    col_start = math.floor((x_min - r_eff - origin_x) / dx)
    col_end = math.ceil((x_max + r_eff - origin_x) / dx)

    for col in range(col_start, col_end + 1):
        cx = origin_x + col * dx
        col_y_offset = (dy / 2.0) if (col % 2 != 0) else 0.0

        row_start = math.floor((y_min - half_h - origin_y - col_y_offset) / dy)
        row_end = math.ceil((y_max + half_h - origin_y - col_y_offset) / dy)

        for row in range(row_start, row_end + 1):
            cy = origin_y + row * dy + col_y_offset

            if hex_intersects_rect(cx, cy, r_eff, x_min, y_min, x_max, y_max):
                centers.append([round(cx, 6), round(cy, 6)])

    return centers


all_outputs = []

for idx, case in enumerate(test_cases):
    side = case["side"]
    stage_error = case.get("stage_error", 0.0)
    care_areas = case.get("care_areas", [])

    # Exact effective side length when hexagon edges erode inward by stage_error
    r_eff = side - (2.0 / math.sqrt(3.0)) * stage_error
    if r_eff <= 0:
        raise ValueError(
            f"Case {idx}: (2/sqrt(3)) * stage_error must be smaller than side ({side})"
        )

    # Add tiny epsilon (1e-6) to pitch so rounding to 6 decimals never causes adjacent effective hexagons to overlap
    pitch_r = r_eff + 1e-6
    dx = 1.5 * pitch_r
    dy = math.sqrt(3) * pitch_r

    if care_areas:
        origin_x = min(a[0] for a in care_areas)
        origin_y = min(a[1] for a in care_areas)
    else:
        origin_x, origin_y = 0.0, 0.0

    seen = set()
    hexagon_centers = []

    for area in care_areas:
        for pt in get_centers_for_area(area, r_eff, dx, dy, origin_x, origin_y):
            coord = tuple(pt)
            if coord not in seen:
                seen.add(coord)
                hexagon_centers.append(pt)

    all_outputs.append(hexagon_centers)

with open(output_path, "w", encoding="utf-8") as outfile:
    json.dump(all_outputs, outfile, indent=4)

print(f"Saved {len(all_outputs)} shot lists to {output_path}")
