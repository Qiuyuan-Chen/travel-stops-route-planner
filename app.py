"""Streamlit day planner for exploring places and comparing visit orders."""

from collections import Counter
from html import escape

import streamlit as st

from places import CATEGORIES, load_places, search
from route_map import draw_route
from routes import EXACT_LIMIT, Trip

SAMPLE = ["way/368014066", "way/459799480", "node/12552300476",
          "way/1078287250", "way/193357104"]
MAX_STOPS = 15


def set_stops(keys):
    """Replace the saved stops when a button is clicked."""
    st.session_state.saved = list(keys)


def move_start():
    """Make the selected start the first saved stop so it survives edits."""
    key = st.session_state.start
    saved = st.session_state.saved
    st.session_state.saved = [key] + [other for other in saved if other != key]


def header(count):
    """Show the area and the size of the local snapshot."""
    st.html(f"""
    <style>
    .stMainBlockContainer {{max-width: 1230px; padding: 3.3rem 2rem 2rem;}}
    [data-testid="stImage"] img {{border-radius: 14px;}}
    .mast {{display:flex; gap:16px; align-items:center; padding-bottom:14px;
            border-bottom:1px solid #d5ddd3; margin-bottom:6px;}}
    .mast strong {{font: bold clamp(27px,3vw,39px) Georgia,serif;
                   letter-spacing:-1px; display:block; color:#153e34;}}
    .eyebrow {{font-size:12px; color:#526e64; letter-spacing:1.5px;
                font-weight:600; text-transform:uppercase;}}
    .detail {{padding:16px 18px; background:#edf2ec; border-radius:12px;
              font-size:15px; line-height:1.55;}}
    .detail strong {{display:block; font: bold 22px Georgia,serif; margin:4px 0;}}
    .stop {{display:flex; align-items:center; gap:12px; padding:9px 0;
            border-bottom:1px solid #dce2da; font-size:16px;}}
    .num {{background:#123f38; color:white; font-size:14px; text-align:center;
           line-height:28px; min-width:28px; border-radius:50%;}}
    .leg {{margin-left:auto; white-space:nowrap; font-size:14px; color:#48645c;}}
    .area {{margin-left:auto; color:#426658; text-align:right; font-size:14px;}}
    @media (max-width:650px) {{
        .area {{display:none}}
        .stMainBlockContainer {{padding-left:1rem; padding-right:1rem;}}
    }}
    </style>
    <div class="mast">
      <div><div class="eyebrow">Michigan &nbsp; / &nbsp; Day trips</div>
        <strong>Ann Arbor day planner</strong></div>
      <div class="area">{count} places<br>OpenStreetMap data</div>
    </div>
    """)


def explore(catalog, labels):
    """Search, filter, inspect one record and optionally add it to the trip."""
    st.subheader("Find a stop", anchor=False)
    query = st.text_input("Name or cuisine", placeholder="Try museum, ramen or pizza")
    category = st.selectbox("Category", ["All", *CATEGORIES])
    results = search(catalog, query, category)
    if not results:
        st.info("No matches. Try a shorter name or choose All.")
        return

    featured = "node/4787322460"  # Frita Batidos in the bundled snapshot
    index = results.index(featured) if not query and category == "All" and featured in results else 0
    key = st.selectbox(f"Matching places ({len(results)})", results, index=index,
                       format_func=labels.get)
    place = catalog[key]
    subtitle = place.category
    if place.cuisine:
        subtitle += " · " + place.cuisine
    st.html(f"""
        <div class="detail">
          <div class="eyebrow">{escape(subtitle)}</div>
          <strong>{escape(place.name)}</strong>
          {escape(place.address or "Street address unavailable")}<br>
          {place.lat:.5f}, {place.lon:.5f} &nbsp; · &nbsp;
          <a href="https://www.openstreetmap.org/{escape(key)}" target="_blank">OpenStreetMap ↗</a>
        </div>
    """)
    saved = st.session_state.saved
    if key in saved:
        st.button("Remove from trip", on_click=set_stops,
                  args=([k for k in saved if k != key],), width="stretch")
    elif len(saved) < MAX_STOPS:
        st.button("Add to trip", type="primary", on_click=set_stops,
                  args=(saved + [key],), width="stretch")
    else:
        st.info(f"Remove a stop to add another. The limit is {MAX_STOPS}.")


def edit_trip(catalog, labels, sample):
    """Keep selections independent of the filters, including a fixed start."""
    st.subheader("Saved stops", anchor=False)
    saved = st.multiselect("Edit your stops", list(catalog), key="saved",
                           format_func=labels.get, max_selections=MAX_STOPS,
                           label_visibility="collapsed", placeholder="Choose stops")
    if saved:
        st.selectbox("Start at", saved, format_func=labels.get,
                     key="start", on_change=move_start)
    reset, clear = st.columns(2)
    reset.button("Load example", on_click=set_stops, args=(sample,), width="stretch")
    clear.button("Clear trip", on_click=set_stops, args=([],), width="stretch")


def itinerary(trip, order, method):
    """Show the ordered stops and offer a plain-text itinerary to take along."""
    rows = []
    lines = ["Ann Arbor day planner", f"{method} | {trip.length(order):,} m",
             "Estimated straight-line legs, one way.", ""]
    for i, key in enumerate(order):
        place = trip.places[key]
        leg = "Start" if i == 0 else f"+{trip.graph[order[i - 1]][key]:,} m"
        color = "#bd4b25" if i == 0 else "#123f38"
        rows.append(f'<div class="stop"><span class="num" style="background:{color}">{i+1}</span>'
                    f'<b>{escape(place.name)}</b><span class="leg">{leg}</span></div>')
        lines.append(f"{i + 1}. {place.name} ({leg})")
        lines.append(place.address or "Street address unavailable")
        lines.append(f"https://www.openstreetmap.org/{key}\n")
    st.html("".join(rows))
    lines.append("Data © OpenStreetMap contributors, ODbL. https://www.openstreetmap.org/copyright")
    st.download_button("Download itinerary", "\n".join(lines), "ann-arbor-trip.txt",
                       mime="text/plain", icon=":material/download:")


def show_routes(stops):
    """Compare the solvers on the same graph and plot the chosen route."""
    st.subheader("Your route", anchor=False)
    if not stops:
        st.info("Add a place to begin, or load the example trip.")
        return

    trip = Trip(stops)
    options = trip.options()
    greedy = trip.length(options["Nearest neighbor"])
    if len(stops) == 1:
        method = "Shortest"
        st.caption("One stop · 0 m. Add another place to compare routes.")
    elif "Shortest" in options:
        best = trip.length(options["Shortest"])
        labels = {"Shortest": f"Shortest  ·  {best:,} m",
                  "Nearest neighbor": f"Nearest neighbor  ·  {greedy:,} m"}
        method = st.radio("Compare visit orders", list(options), horizontal=True,
                          format_func=labels.get, label_visibility="collapsed")
        if greedy == best:
            st.write("Nearest neighbor matches the shortest distance for these stops.")
        else:
            st.write(f"Checking every order saves **{greedy - best:,} m** over nearest neighbor.")
    else:
        method = "Nearest neighbor"
        st.write(f"**Nearest neighbor  ·  {greedy:,} m**")
        st.caption(f"Above {EXACT_LIMIT} stops, exhaustive search is skipped. This order may be longer.")

    order = options[method]
    st.image(draw_route([trip.places[key] for key in order]), width="stretch")
    st.caption("One way · Straight-line estimates only · Map © [OpenStreetMap contributors]"
               "(https://www.openstreetmap.org/copyright)")
    itinerary(trip, order, method)


def main():
    """Start the app with an editable example of a day in Ann Arbor."""
    st.set_page_config(page_title="Ann Arbor day planner", layout="wide")
    catalog = load_places()
    counts = Counter(p.name for p in catalog.values())
    labels = {key: p.name if counts[p.name] == 1 else f"{p.name} ({key})"
              for key, p in catalog.items()}
    sample = [key for key in SAMPLE if key in catalog]
    if "saved" not in st.session_state:
        set_stops(sample or list(catalog)[:4])

    header(len(catalog))
    left, right = st.columns([2, 3], gap="large")
    with left:
        explore(catalog, labels)
        edit_trip(catalog, labels, sample or list(catalog)[:4])
    with right:
        show_routes([catalog[key] for key in st.session_state.saved])


if __name__ == "__main__":
    main()
