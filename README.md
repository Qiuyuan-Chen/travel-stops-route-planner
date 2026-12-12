# Travel Stops and Route Planner

Qiuyuan Chen · SI 507 · Fall 2026 · Lab 005

**[Open the interactive day planner](https://qiuyuan-chen.github.io/travel-stops-route-planner/)** · [Compare routes](https://qiuyuan-chen.github.io/travel-stops-route-planner/#compare) · [Run the four-stop test](https://qiuyuan-chen.github.io/travel-stops-route-planner/#test)

Which stop should come after the Ann Arbor Hands-On Museum? In the five-stop example, Zingerman's Deli is 24 meters closer to the museum than the Art Center. Going to the Art Center first still saves **230 meters** over the whole trip.

Explore 384 places around Ann Arbor, choose a start and compare two visiting orders. The distances are coordinate estimates. The map shows the order of visits and cannot give turn-by-turn directions.

## Open in a browser

The public site uses [Pyodide](https://pyodide.org/en/0.27.7/usage/webworker.html) to run [places.py](places.py) and [routes.py](routes.py) in your browser. No account or local install is required. Allow a few seconds for the first load. The page needs an internet connection to load Python and pytest from jsDelivr. Search terms and saved stops stay in your tab.

Use **Compare routes** to see the same stops side by side. The slider shows how the amount of work grows. **Test the claim** displays the last section of SPEC.md and the relevant source from [test_routes.py](tests/test_routes.py). **Run test** executes that one test with pytest in the browser. Use the local commands below for the complete suite and the Streamlit interface.

## Run the project locally

Use Python 3.11–3.13. I tested the project with Python 3.13.7. Run these commands in a terminal on macOS or Linux with access to the repository.

```sh
git clone https://github.com/Qiuyuan-Chen/travel-stops-route-planner.git
cd travel-stops-route-planner
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python places.py
pytest
streamlit run app.py
```

The clone includes the data. `python places.py` reads [the CSV](data/places.csv) and should print `Loaded 384 places in the Ann Arbor area.` The [map](data/ann_arbor.png) is also local. No API key, download step or network connection is needed after installation. Open the local URL printed by Streamlit, normally [localhost:8501](http://localhost:8501). Press Ctrl+C in the terminal to stop it.

On Windows, use `py -3.13 -m venv .venv` and `.venv\Scripts\Activate.ps1` in PowerShell in place of the two environment commands.

## Try it

1. **Find places.** Search for `ramen` in the Restaurant category. RamenYa matches by name and Slurping Turtle matches by cuisine.
2. **Inspect a place.** Pick Slurping Turtle from Matching places. Check its address and coordinates, then click **Add to trip**. Changing filters keeps your saved stops. You can also remove stops, clear the trip or pick a different start.
3. **Compare routes.** Click **Load example** and switch between **Shortest** and **Nearest neighbor**. Follow the numbered dots from the orange start. The two totals are 2,320 m and 2,550 m. Download the current itinerary as a text file with addresses, estimated leg lengths and links.

The app compares both methods through nine stops. At ten to fifteen stops it shows only nearest neighbor. Saved stops last for the browser session. Download the itinerary before refreshing the page.

## Check the decision

Run these commands from the project folder with the environment active.

```sh
pytest -v tests/test_routes.py::test_greedy_trap
python benchmark.py
```

The first command checks a four-stop case with a known shortest order. The second measures graph construction and both searches on growing sets of real places. [SPEC.md](SPEC.md) explains the input, distance rule, timing results and limitations. [AI_LOG.md](AI_LOG.md) records how I used AI.

## Data and optional refresh

Place data and map geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/). The included files were built from two [Overpass API](https://wiki.openstreetmap.org/wiki/Overpass_API) responses dated December 12, 2026.

For reproducible grading, use the included files. To collect a **new** snapshot in a separate copy, run the following from that copy's root. The last command replaces its CSV and PNG. The public service can time out. New map edits can change IDs, counts and results, including the example values checked in the interface tests.

```sh
curl -fsSG https://overpass-api.de/api/interpreter --data-urlencode 'data@data/places.overpassql' -o places.json
curl -fsSG https://overpass-api.de/api/interpreter --data-urlencode 'data@data/map.overpassql' -o map.json
python prepare_data.py places.json map.json
python places.py
```
