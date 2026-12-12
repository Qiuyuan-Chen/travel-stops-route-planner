"""Compare two open routes on the same weighted graph of selected places."""

EXACT_LIMIT = 9


class Trip:
    """A day trip whose first selected Place is the fixed starting point.

    Invariants: at least one stop, distinct place IDs, a symmetric distance
    for each pair and zero self-distance. Both solvers return lists of IDs
    starting at the first stop, visiting each stop once, with no return leg.
    """

    def __init__(self, stops):
        if not stops:
            raise ValueError("Select at least one stop.")
        self.places = {place.place_id: place for place in stops}
        if len(self.places) != len(stops):
            raise ValueError("Each stop must have a different ID.")
        self.start = stops[0].place_id
        self.graph = {key: {key: 0} for key in self.places}
        for i, place in enumerate(stops):
            for other in stops[i + 1:]:
                meters = place.distance_to(other)
                self.graph[place.place_id][other.place_id] = meters
                self.graph[other.place_id][place.place_id] = meters

    def length(self, order):
        """Add the weights of consecutive legs in an order of known IDs."""
        total = 0
        for i in range(1, len(order)):
            total += self.graph[order[i - 1]][order[i]]
        return total

    def nearest_neighbor(self):
        """Pick the closest remaining stop, breaking ties by ID."""
        remaining = set(self.places)
        remaining.remove(self.start)
        order = [self.start]
        while remaining:
            current = order[-1]
            closest = min(remaining, key=lambda key: (self.graph[current][key], key))
            order.append(closest)
            remaining.remove(closest)
        return order

    def exact(self):
        """Check every possible suffix and keep the first minimum in ID order."""
        if len(self.places) > EXACT_LIMIT:
            raise ValueError(f"Exact search supports at most {EXACT_LIMIT} stops.")
        remaining = sorted(key for key in self.places if key != self.start)
        best_order, _ = self._search([self.start], remaining)
        return best_order

    def _search(self, path, remaining):
        """Try each possible next stop recursively. Score only complete paths."""
        if not remaining:
            return path, self.length(path)

        best_order = None
        best_length = float("inf")
        for i, key in enumerate(remaining):
            rest = remaining[:i] + remaining[i + 1:]
            order, meters = self._search(path + [key], rest)
            if meters < best_length:
                best_order = order
                best_length = meters
        return best_order, best_length

    def options(self):
        """Recommend an exact route when feasible, otherwise use greedy alone."""
        orders = {}
        if len(self.places) <= EXACT_LIMIT:
            orders["Shortest"] = self.exact()
        orders["Nearest neighbor"] = self.nearest_neighbor()
        return orders
