from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

from PIL import Image, ImageDraw

from mongo_config import get_client


def flatten_coordinates(coords: list) -> list[tuple[float, float]]:
    if not coords:
        return []
    if isinstance(coords[0][0], list):
        flattened: list[tuple[float, float]] = []
        for inner in coords:
            flattened.extend(flatten_coordinates(inner))
        return flattened
    return [(float(lon), float(lat)) for lon, lat in coords]


def get_polygons() -> list[list[tuple[float, float]]]:
    client = get_client()
    db = client.get_database("restaurants")
    collection = db.get_collection("neighborhoods")
    polygons: list[list[tuple[float, float]]] = []
    for doc in collection.find({}):
        coords = doc.get("coordinates") or doc.get("geometry", {}).get("coordinates")
        if not coords:
            continue
        polygons.append(flatten_coordinates(coords))
    return polygons


def scale_points(points: list[tuple[float, float]], width: int, height: int, padding: int = 20) -> list[tuple[int, int]]:
    if not points:
        return []

    xs = [x for x, _ in points]
    ys = [y for _, y in points]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    scale_x = (width - 2 * padding) / (max_x - min_x) if max_x != min_x else 1.0
    scale_y = (height - 2 * padding) / (max_y - min_y) if max_y != min_y else 1.0
    scale = min(scale_x, scale_y)
    return [
        (
            int((x - min_x) * scale + padding),
            int(height - ((y - min_y) * scale + padding)),
        )
        for x, y in points
    ]


def draw_polygons(polygons: list[list[tuple[float, float]]], output_path: str = "neighborhoods.png") -> None:
    width, height = 1200, 800
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)

    all_points = [pt for poly in polygons for pt in poly]
    if not all_points:
        print("Keine Polygone gefunden.")
        return

    for polygon in polygons:
        scaled = scale_points(polygon, width, height)
        if len(scaled) > 2:
            draw.polygon(scaled, outline="blue")
        elif len(scaled) == 2:
            draw.line(scaled, fill="blue", width=2)

    image.save(output_path)
    print(f"Bild gespeichert: {output_path}")


def main() -> None:
    polygons = get_polygons()
    draw_polygons(polygons)


if __name__ == "__main__":
    main()
