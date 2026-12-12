"""Check route correctness independently of the map or network."""

from itertools import permutations
from math import factorial

import pytest

from places import Place, load_places
from routes import EXACT_LIMIT, Trip


def point(key, lon, lat=0):
    """Make a small, measurable test case in degrees."""
    return Place(key, key, "Park", lat, lon)


def test_greedy_trap():
    """A greedy substitution passes visit-once checks but loses 111 meters."""
    trip = Trip([point("A", 0), point("B", .001),
                 point("C", -.002), point("D", .003)])
    best = trip.exact()
    assert best == ["A", "C", "B", "D"]
    assert trip.length(best) == 778
    greedy = trip.nearest_neighbor()
    assert greedy == ["A", "B", "D", "C"]
    assert trip.length(greedy) == 889


def test_great_circle_and_rounding():
    """One degree of longitude shrinks at higher latitude."""
    assert point("a", 0).distance_to(point("b", 1)) == 111195
    assert point("a", 0, 60).distance_to(point("b", 1, 60)) == 55597
    assert point("a", 0).distance_to(point("b", 0)) == 0


def test_open_route_keeps_first_stop_and_omits_return():
    """A free start or a hidden return leg would change the cost."""
    trip = Trip([point("middle", .001), point("right", .003), point("left", 0)])
    for order in trip.options().values():
        assert order == ["middle", "left", "right"]
        assert trip.length(order) == 445


def test_distinct_ids_at_the_same_location_tie_by_id():
    """Do not drop a stop just because its distance is zero."""
    trip = Trip([point("Z", 0), point("B", 0), point("A", 0)])
    for order in trip.options().values():
        assert order == ["Z", "A", "B"]
        assert trip.length(order) == 0


def test_one_stop():
    trip = Trip([point("A", 0)])
    assert trip.nearest_neighbor() == trip.exact() == ["A"]
    assert trip.length(["A"]) == 0


def test_reject_empty_and_repeated_id():
    with pytest.raises(ValueError, match="at least one"):
        Trip([])
    with pytest.raises(ValueError, match="different ID"):
        Trip([point("A", 0), point("A", 1)])


@pytest.mark.parametrize("size", [2, 4, 6, 7])
def test_exact_matches_independent_permutations(size):
    """Use a separate order generator and sum adjacent distances directly."""
    places = list(load_places().values())[3:3 + size]
    trip = Trip(places)
    costs = []
    for suffix in permutations(places[1:]):
        route = (places[0],) + suffix
        meters = sum(a.distance_to(b) for a, b in zip(route, route[1:]))
        costs.append((meters, [place.place_id for place in route]))
    best_cost, best_order = min(costs)
    assert trip.exact() == best_order
    assert trip.length(best_order) == best_cost
    greedy = trip.nearest_neighbor()
    assert greedy[0] == places[0].place_id
    assert sorted(greedy) == sorted(trip.places)
    assert trip.length(greedy) >= best_cost


def test_exact_limit_counts_all_suffixes(monkeypatch):
    """At nine stops the fixed start leaves exactly eight factorial orders."""
    trip = Trip(list(load_places().values())[:EXACT_LIMIT])
    original_length = trip.length
    calls = 0

    def counted_length(order):
        nonlocal calls
        calls += 1
        return original_length(order)

    monkeypatch.setattr(trip, "length", counted_length)
    order = trip.exact()
    assert len(order) == EXACT_LIMIT == 9
    assert calls == factorial(8)


def test_ten_stops_skip_exact_search():
    trip = Trip(list(load_places().values())[:10])
    with pytest.raises(ValueError, match="9"):
        trip.exact()
    assert list(trip.options()) == ["Nearest neighbor"]


def test_greedy_handles_the_full_catalog():
    places = list(load_places().values())
    trip = Trip(places)
    order = trip.nearest_neighbor()
    assert order[0] == places[0].place_id
    assert sorted(order) == sorted(trip.places)
    assert trip.length(order) > 0
