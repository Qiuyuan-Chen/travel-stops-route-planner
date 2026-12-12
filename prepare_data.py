"""Convert the two saved Overpass JSON responses to offline project files."""

import csv
import json
import sys

from PIL import Image, ImageDraw

from places import DATA, Place
from route_map import BACKGROUND, SIZE, project


def read_elements(path):
    """Reject incomplete Overpass responses before replacing a good snapshot."""
    with open(path, encoding="utf-8") as source:
        response = json.load(source)
    if response.get("remark") or not response.get("elements"):
        raise ValueError(response.get("remark") or "Empty Overpass response.")
    print(path, response["osm3s"]["timestamp_osm_base"], len(response["elements"]))
    return response["elements"]


def as_place(row):
    """Convert one named OSM node or area to a Place, skipping unusable rows."""
    tags = row.get("tags", {})
    if tags.get("amenity") == "restaurant":
        category = "Restaurant"
    elif tags.get("tourism") in ("attraction", "museum", "gallery", "viewpoint", "zoo"):
        category = tags["tourism"].title()
        if category == "Zoo":
            category = "Attraction"
    elif tags.get("leisure") in ("park", "garden"):
        category = tags["leisure"].title()
    else:
        return None

    if row.get("type") not in ("node", "way", "relation") or not row.get("id"):
        return None
    point = row if row["type"] == "node" else row.get("center", {})
    try:
        lat, lon = float(point["lat"]), float(point["lon"])
    except (KeyError, TypeError, ValueError):
        return None
    if not (42.240 <= lat <= 42.320 and -83.800 <= lon <= -83.680):
        return None

    name = tags.get("name", "").strip()
    if not name:
        return None
    key = f"{row['type']}/{row['id']}"
    address = (tags.get("addr:housenumber", "") + " " + tags.get("addr:street", "")).strip()
    cuisine = tags.get("cuisine", "").replace("_", " ").replace(";", ", ")
    return Place(key, name, category, lat, lon, cuisine, address)


def clean_places(rows):
    """Keep the first ID and merge likely duplicates within 50 meters."""
    by_name = {}
    places = {}
    for row in rows:
        place = as_place(row)
        if place is None or place.place_id in places:
            continue
        group = (place.name.casefold(), place.category)
        previous = by_name.setdefault(group, [])
        if any(place.distance_to(other) <= 50 for other in previous):
            continue
        places[place.place_id] = place
        previous.append(place)
    return sorted(places.values(), key=lambda p: (p.name.casefold(), p.place_id))


def draw_background(ways):
    """Draw parks, water, and roads in layers on a fixed local map."""
    image = Image.new("RGB", SIZE, BACKGROUND)
    draw = ImageDraw.Draw(image)
    layers = {"green": [], "water": [], "river": [], "street": [], "road": []}
    for way in ways:
        tags = way.get("tags", {})
        points = [project(pt["lat"], pt["lon"]) for pt in way.get("geometry", []) if pt]
        if len(points) < 2:
            continue
        if "highway" in tags:
            major = tags["highway"] in ("motorway", "trunk", "primary", "secondary", "tertiary")
            layers["road" if major else "street"].append(points)
        elif tags.get("waterway") == "river":
            layers["river"].append(points)
        elif len(points) >= 4 and points[0] == points[-1]:
            layers["water" if tags.get("natural") == "water" else "green"].append(points)

    for points in layers["green"]:
        draw.polygon(points, fill="#c7dfc7")
    for points in layers["water"]:
        draw.polygon(points, fill="#9fcedb")
    for points in layers["river"]:
        draw.line(points, fill="#9fcedb", width=9)
    for points in layers["street"]:
        draw.line(points, fill="#ffffff", width=3)
    for points in layers["road"]:
        draw.line(points, fill="#d6d6c9", width=7)
    for points in layers["road"]:
        draw.line(points, fill="#fffef8", width=5)
    return image.quantize(colors=8)


def prepare(places_path, map_path):
    """Save a cleaned CSV and cartographic backdrop using the supplied JSON."""
    places = clean_places(read_elements(places_path))
    if not places:
        raise ValueError("No usable places.")
    image = draw_background(read_elements(map_path))
    with open(DATA / "places.csv", "w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(["place_id", "name", "category", "lat", "lon", "cuisine", "address"])
        for p in places:
            writer.writerow([p.place_id, p.name, p.category, p.lat, p.lon, p.cuisine, p.address])
    image.save(DATA / "ann_arbor.png", optimize=True)
    print(f"Saved {len(places)} places and one map.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python prepare_data.py places.json map.json")
    prepare(sys.argv[1], sys.argv[2])
