"""Exercise the Streamlit interface using the included snapshot."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

from app import SAMPLE
from places import load_places

APP = Path(__file__).resolve().parents[1] / "app.py"


def test_switch_routes_and_change_start():
    app = AppTest.from_file(str(APP), default_timeout=20).run()
    assert not app.exception
    assert app.radio[0].value == "Shortest"
    assert "230 m" in app.markdown[0].value
    assert "+368 m" in app.get("html")[-1].proto.body

    app.radio[0].set_value("Nearest neighbor").run()
    assert "+344 m" in app.get("html")[-1].proto.body
    app.selectbox[-1].select(SAMPLE[1]).run()
    assert app.session_state["saved"][0] == SAMPLE[1]
    assert not app.exception


def test_search_save_remove_and_reset():
    app = AppTest.from_file(str(APP), default_timeout=20).run()
    app.button[-1].click().run()
    assert app.session_state["saved"] == []
    app.text_input[0].input("ramen").run()
    app.selectbox[0].select("Restaurant").run()
    # The two examples match for different reasons: name and cuisine.
    assert {"RamenYa", "Slurping Turtle"} <= set(app.selectbox[1].options)
    selected = app.selectbox[1].value
    assert "RamenYa" in app.get("html")[1].proto.body
    app.button[0].click().run()
    assert app.session_state["saved"] == [selected]
    assert "0 m" in app.caption[0].value
    app.text_input[0].input("no such xxyyzz").run()
    assert app.info and app.session_state["saved"] == [selected]
    app.text_input[0].input("ramen").run()
    assert app.button[0].label == "Remove from trip"
    app.button[0].click().run()
    assert app.session_state["saved"] == []
    app.button[-2].click().run()
    assert app.session_state["saved"] == SAMPLE
    assert not app.exception


def test_remove_start_then_switch_to_a_longer_trip():
    app = AppTest.from_file(str(APP), default_timeout=20).run()
    app.multiselect[0].unselect(SAMPLE[0]).run()
    assert app.selectbox[-1].value == SAMPLE[1]
    app.multiselect[0].set_value(list(load_places())[:10]).run()
    assert not app.radio
    assert "Nearest neighbor" in app.markdown[0].value
    assert "skipped" in app.caption[0].value
    assert not app.exception
