"""Time both algorithms on growing prefixes of one real, repeatable input."""

from math import factorial
from statistics import median
from time import perf_counter

from places import load_places
from routes import EXACT_LIMIT, Trip


def measure(function, *args):
    """Return the median milliseconds over five runs and the last result."""
    times = []
    for _ in range(5):
        start = perf_counter()
        result = function(*args)
        times.append((perf_counter() - start) * 1000)
    return median(times), result


def main():
    """Keep graph construction separate from the two order searches."""
    catalog = load_places()
    stops = list(catalog.values())
    print("stops   graph ms   greedy ms   exact ms   orders   greedy m   exact m")
    for n in [4, 5, 6, 7, 8, 9, 10, 15, 50, 100, len(stops)]:
        if n > len(stops):
            continue
        build_ms, trip = measure(Trip, stops[:n])
        greedy_ms, greedy = measure(trip.nearest_neighbor)
        exact_time, orders, exact_distance = "-", "-", "-"
        if n <= EXACT_LIMIT:
            exact_ms, exact = measure(trip.exact)
            exact_time = f"{exact_ms:.4f}"
            orders = str(factorial(n - 1))
            exact_distance = str(trip.length(exact))
        print(f"{n:5} {build_ms:10.4f} {greedy_ms:11.4f} {exact_time:>10} "
              f"{orders:>8} {trip.length(greedy):10} {exact_distance:>9}")


if __name__ == "__main__":
    main()
