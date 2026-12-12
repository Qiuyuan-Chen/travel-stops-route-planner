"""Small bridge between browser controls and the same Python used by Streamlit."""

import io
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path

from places import CATEGORIES, load_places, search
from routes import Trip

CATALOG = load_places()
ROOT = Path(__file__).resolve().parents[1]


def initial_data():
    """Return the records, actual SPEC sentence and source of the live test."""
    spec = (ROOT / "SPEC.md").read_text(encoding="utf-8")
    tests = (ROOT / "tests/test_routes.py").read_text(encoding="utf-8")
    start = tests.index("def point(")
    end = tests.index("\ndef test_great_circle", start)
    return {
        "places": {key: vars(p) for key, p in CATALOG.items()},
        "categories": CATEGORIES,
        "claim": spec.split("## 4. Falsification line")[1].strip(),
        "test": tests[start:end].strip(),
    }


def find(text, category):
    """Match a name or cuisine with the selected category."""
    return search(CATALOG, text, category)


def plan(keys):
    """Return each available order and the weights of its successive legs."""
    if not keys:
        return {}
    trip = Trip([CATALOG[key] for key in keys])
    routes = {}
    for method, order in trip.options().items():
        legs = [trip.graph[a][b] for a, b in zip(order, order[1:])]
        routes[method] = {"order": order, "legs": [0] + legs, "total": trip.length(order)}
    return routes


def check():
    """Run the actual greedy-trap test and pass its exit code and output to the UI."""
    import pytest

    output = io.StringIO()
    target = str(ROOT / "tests/test_routes.py") + "::test_greedy_trap"
    with redirect_stdout(output), redirect_stderr(output):
        status = pytest.main(["-q", "--color=no", "--capture=sys", "-p", "no:cacheprovider",
                              "--disable-warnings", target])
    return {"status": int(status), "output": output.getvalue().strip()}
