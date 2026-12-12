"""Read the local Ann Arbor catalog and work with individual places."""

import csv
import math
from pathlib import Path

DATA = Path(__file__).parent / "data"
CATEGORIES = ("Restaurant", "Museum", "Gallery", "Attraction", "Viewpoint", "Park", "Garden")


class Place:
    """One named location with a unique source ID in the catalog.

    Invariants: ID and name are nonempty, category is supported, and coordinates
    are finite decimal degrees on Earth. Missing cuisine and address are "".
    """

    def __init__(self, place_id, name, category, lat, lon, cuisine="", address=""):
        self.place_id = place_id.strip()
        self.name = " ".join(name.split())
        self.category = category
        self.lat = float(lat)
        self.lon = float(lon)
        self.cuisine = cuisine.strip()
        self.address = address.strip()
        if not self.place_id or not self.name or category not in CATEGORIES:
            raise ValueError("A place needs an ID, a name and a valid category.")
        if not (-90 <= self.lat <= 90 and -180 <= self.lon <= 180):
            raise ValueError("Invalid coordinates.")

    def matches(self, query, category):
        """Check category and a case-insensitive substring in name or cuisine."""
        text = " ".join(query.split()).casefold()
        return (category == "All" or category == self.category) and (
            text in self.name.casefold() or text in self.cuisine.casefold()
        )

    def distance_to(self, other):
        """Return the great-circle distance rounded to the nearest meter."""
        lat1 = math.radians(self.lat)
        lat2 = math.radians(other.lat)
        delta_lat = lat2 - lat1
        delta_lon = math.radians(other.lon - self.lon)
        a = (math.sin(delta_lat / 2) ** 2
             + math.cos(lat1) * math.cos(lat2) * math.sin(delta_lon / 2) ** 2)
        angle = 2 * math.asin(math.sqrt(min(1, a)))
        return round(6371000 * angle)


def load_places(path=DATA / "places.csv"):
    """Read the cleaned snapshot, rejecting duplicate IDs or corrupt rows."""
    catalog = {}
    with open(path, encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            place = Place(**row)
            if place.place_id in catalog:
                raise ValueError("Duplicate place ID: " + place.place_id)
            catalog[place.place_id] = place
    if not catalog:
        raise ValueError("The catalog is empty.")
    return catalog


def search(catalog, query="", category="All"):
    """Return matching IDs in catalog order, which is alphabetical in the CSV."""
    return [key for key, place in catalog.items() if place.matches(query, category)]


if __name__ == "__main__":
    places = load_places()
    print(f"Loaded {len(places)} places in the Ann Arbor area.")
    for group in CATEGORIES:
        print(f"{group}: {len(search(places, category=group))}")
