# Travel Stops and Route Planner

## 1. What the system claims to do

Help someone plan one day in the Ann Arbor area. The user gives a search term, an optional category, a set of saved stops and a starting stop. The output is a numbered order, a map, estimated meters per leg and the total. The user can download that order as text.

- **Find.** Normalize whitespace and ignore case. Match a substring of either the name or the cuisine and require the selected category unless it is All. Blank text includes every place in that category. Results follow the alphabetized CSV. A search with no matches leaves the trip intact.
- **Inspect.** Selecting a result shows its name, category, coordinates, a link to the source and any available cuisine and street address. A missing address is labeled. Distinct IDs with the same name get different labels.
- **Plan.** The app starts with five editable stops. The first saved stop is the default start. Choosing a new start moves it to the front. Removing it makes the next saved stop the start. No stops gives a prompt and one stop gives 0 m. Users can save up to 15 unique IDs in a browser session.
- **Compare.** Every order starts at the same selected stop and visits every saved ID once. The last stop is free and there is no return trip. For 2–9 stops the app shows both totals and defaults to the shortest order. For 10–15 stops it shows nearest neighbor alone and warns that a shorter order may exist.

The estimate ignores streets, entrances, traffic, opening hours and access restrictions. A line across a river does not imply a crossing. Nearby markers can overlap, so the numbered list is the reference for visit order.

The local Streamlit app and the public browser version share the catalog, Python search and route solvers. The browser version also compares routes side by side and runs the four-stop test on demand. Its slider shows theoretical operation counts, separate from the measured times in Section 3.

## 2. Data contract

Both inputs come from [OpenStreetMap](https://www.openstreetmap.org/copyright) through the [Overpass interpreter](https://overpass-api.de/api/interpreter). The project includes the processed data, both queries and [the preparation script](prepare_data.py). Neither version requests live map data. The browser version needs network access to load the project files and the Pyodide runtime. Each Overpass download must be JSON with a nonempty `elements` array and an `osm3s.timestamp_osm_base`. A response with an error remark is rejected. Tags are assumed to be strings. The snapshot is a rectangle around the city, so it can include places outside city limits and omit others.

**Places.** The [place query](data/places.overpassql) returned 388 elements on 2026-12-12 at 22:10:06 UTC. Use `type/id` as a string key so a node and a way can share a numeric ID. Take node `lat` and `lon` directly. For ways and relations use the [bounding-box center](https://wiki.openstreetmap.org/wiki/Overpass_API/Overpass_QL#out), which can fall outside a polygon. Reject unsupported types, missing IDs, blank names, missing or nonnumeric coordinates, and points outside 42.240–42.320° N and 83.680–83.800° W, inclusive.

| CSV field | Source and transformation |
| --- | --- |
| place_id, name | Combine type and ID with a slash. Trim and collapse whitespace in the name. |
| category | Prefer amenity=restaurant, then tourism in attraction, museum, gallery, viewpoint or zoo, then leisure in park or garden. Use title case and treat a zoo as an attraction. Skip unmatched tags. |
| lat, lon | Decimal degrees at the representative point. Preserve source precision for distances. |
| cuisine, address | Replace cuisine underscores with spaces and semicolons with comma-space. Join house number and street with a space. Missing details become empty strings. |

Keep the first usable row for an ID. For the same case-insensitive name and category, skip a new record within 50 rounded meters of an already kept one. This can merge neighboring branches or miss aliases. Three out-of-bounds centers and one likely duplicate were removed. Sort by case-folded name, then ID. The [UTF-8 CSV](data/places.csv) contains 384 rows, including 237 restaurants. The loader expects the seven columns above and rejects empty catalogs and repeated IDs.

**Map.** The [background query](data/map.overpassql) returned 5,657 ways on 2026-12-12 at 22:11:05 UTC. The script uses `geometry` point sequences and `highway`, `waterway`, `natural` and `leisure` tags. It draws closed green areas and water polygons, river lines and selected road classes on a 3,200 by 2,880 pixel [image](data/ann_arbor.png). Linear longitude and latitude scales cover −83.812 to −83.668 and 42.232 to 42.328. North is up. This simplified backdrop omits some streets and complex polygons. It never supplies graph weights.

## 3. Data structure and algorithm decision

I use exhaustive search for short days and nearest neighbor when the list gets longer. The alternative of always choosing the closest stop is fast but can leave an expensive last leg. Always checking every order would make a large selection impractical.

A `Place` stores one catalog record. A `Trip` requires at least one place and rejects repeated IDs. It builds a complete undirected graph as a dictionary of dictionaries for just the chosen places. Each pair shares one integer weight, even if the weight is zero. For each pair, use the haversine formula with radius 6,371,000 m and Python's `round` to the nearest meter **before** summing. The diagonal is zero. Optimality refers to this sum of rounded edges.

- **Exhaustive search** fixes the start and recursively tries each remaining ID in ascending string order. Every possible suffix occurs exactly once because each branch removes just its chosen ID. Keep the first minimum. This returns the lexicographically smallest ID sequence among equal minima.
- **Nearest neighbor** keeps a set of unvisited IDs. Choose the smallest pair of (distance from the current stop, ID), append it and remove it from the set. This guarantees a complete order, with no guarantee of optimality.

Let M be the number of catalog rows and n the number of selected stops. Assume bounded-length fields and expected constant-time dictionary and set operations.

| Operation | Exhaustive | Nearest neighbor |
| --- | --- | --- |
| Load CSV or filter it | O(M) | O(M) |
| Look up a place by ID | O(1) | O(1) |
| Build the selected graph | O(n²) time and space | O(n²) time and space |
| Find an order after graph construction | O(n × (n−1)!) | O(n²) |
| Sum the legs or export an order | O(n) | O(n) |

The recursive search scores (n−1)! full paths with n−1 edges each. It holds one branch of list copies at a time, using O(n²) extra space. Greedy examines n(n−1)/2 candidates and uses O(n) extra space. Both reuse the same graph. The map is drawn at fixed resolution.

**A real difference.** From the Ann Arbor Hands-On Museum, the default exact order continues to the Art Center, Nickels Arcade, Zingerman's Deli and Broadway Park. Its four legs are 368 + 681 + 766 + 505 = **2,320 m**. Greedy goes to the deli first, then Broadway Park, Nickels Arcade and the Art Center. Its legs are 344 + 505 + 1,020 + 681 = **2,550 m**. Saving 24 m on the first leg costs 230 m overall.

**Scale check.** Each row uses the first n alphabetized places in the bundled CSV, starting at the first one. Median milliseconds over five runs on Python 3.13.7, with graph creation timed separately, using `python benchmark.py`. These times vary by computer.

| Stops | Graph ms | Greedy ms | Exhaustive ms | Complete orders scored |
| ---: | ---: | ---: | ---: | ---: |
| 4 | 0.0053 | 0.0015 | 0.0070 | 6 |
| 6 | 0.0104 | 0.0025 | 0.1397 | 120 |
| 8 | 0.0182 | 0.0041 | 6.2223 | 5,040 |
| 9 | 0.0225 | 0.0047 | 53.6463 | 40,320 |
| 15 | 0.0656 | 0.0119 | skipped | — |
| 100 | 2.8081 | 0.4410 | skipped | — |
| 384 | 43.6447 | 7.6519 | skipped | — |

At ten stops the next exhaustive run would score 362,880 orders. At fifteen it would score 87,178,291,200, while greedy inspects just 105 candidates. I chose nine as a conservative limit for interactive use. The larger rows exercise the solver directly. Graph construction takes more time than greedy on the full catalog.

## 4. Falsification line

If the exact route from A for four stops on the equator at longitudes A = 0°, B = 0.001°, C = −0.002° and D = 0.003° does not return A → C → B → D with a total of 778 meters, the shortest-route claim fails.
