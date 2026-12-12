"""Test the source contract, catalog and user searches."""

import pytest

from places import Place, load_places, search
from prepare_data import as_place, clean_places, read_elements


def restaurant():
    """An example source row with optional tags and repeated whitespace."""
    return {"type": "node", "id": 20, "lat": 42.28, "lon": -83.74,
            "tags": {"name": "  North   Cafe ", "amenity": "restaurant",
                     "cuisine": "coffee_shop;bagel", "addr:housenumber": "7",
                     "addr:street": "Main Street"}}


def test_node_fields_and_cleaning():
    place = as_place(restaurant())
    assert place.place_id == "node/20"
    assert place.name == "North Cafe"
    assert place.category == "Restaurant"
    assert place.address == "7 Main Street"
    assert place.cuisine == "coffee shop, bagel"


@pytest.mark.parametrize("kind", ["way", "relation"])
def test_area_center_and_missing_optional_fields(kind):
    row = {"type": kind, "id": 20, "center": {"lat": 42.29, "lon": -83.75},
           "tags": {"name": "Art", "tourism": "museum"}}
    places = clean_places([restaurant(), row])
    assert [p.place_id for p in places] == [kind + "/20", "node/20"]
    museum = places[0]
    assert (museum.lat, museum.lon) == (42.29, -83.75)
    assert museum.cuisine == museum.address == ""


@pytest.mark.parametrize("change", [
    {"tags": {"name": "  ", "leisure": "park"}}, {"lat": 42.33},
    {"lon": None}, {"lat": "nan"}, {"type": "way"}, {"id": None},
    {"tags": {"name": "Shop", "shop": "bakery"}},
])
def test_skip_unusable_source_rows(change):
    row = restaurant()
    row.update(change)
    assert as_place(row) is None


def test_merge_nearby_duplicates_but_keep_other_branches():
    first = restaurant()
    near = dict(first, id=21, lat=42.2802)
    far = dict(first, id=22, lat=42.287)
    places = clean_places([first, first, near, far])
    assert [p.place_id for p in places] == ["node/20", "node/22"]


def test_search_combines_category_and_text():
    restaurant_place = as_place(restaurant())
    park = Place("way/1", "North Park", "Park", 42.28, -83.75)
    catalog = {p.place_id: p for p in [restaurant_place, park]}
    assert search(catalog) == ["node/20", "way/1"]
    assert search(catalog, "  NORTH  ", "Park") == ["way/1"]
    assert search(catalog, "COFFEE  shop") == ["node/20"]
    assert search(catalog, "bagel", "Park") == []
    assert search(catalog, "missing") == []


def test_bad_coordinates_fail_at_construction():
    with pytest.raises(ValueError):
        Place("x", "North", "Park", 95, 0)


def test_invalid_snapshot_is_rejected(tmp_path):
    path = tmp_path / "invalid.csv"
    fields = "place_id,name,category,lat,lon,cuisine,address\n"
    path.write_text(fields, encoding="utf-8")
    with pytest.raises(ValueError, match="empty"):
        load_places(path)
    path.write_text(fields + "a,West,Park,42,-83,,\n" * 2, encoding="utf-8")
    with pytest.raises(ValueError, match="Duplicate"):
        load_places(path)


def test_partial_download_is_not_a_valid_source(tmp_path):
    path = tmp_path / "incomplete.json"
    path.write_text('{"remark": "timeout", "elements": [{}]}', encoding="utf-8")
    with pytest.raises(ValueError, match="timeout"):
        read_elements(path)
