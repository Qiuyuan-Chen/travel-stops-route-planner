# AI use log

This log covers the planning and implementation sessions for Travel Stops and Route Planner. The application itself does not call an AI model.

## 2026-10-17 · Pre-proposal ideas · ChatGPT

I asked for project ideas related to photography and travel and for short descriptions in everyday English. I kept the idea of finding attractions and restaurants and deciding which to visit first. I narrowed the question to visiting order because I could compare two approaches on the same places without needing travel-time data.

## 2026-12-08 · Requirements and proposal · ChatGPT / Codex

I asked the model to explain the updated assignment, including the AI log, and help write the proposal and check-in. I chose Ann Arbor and kept OpenStreetMap, exhaustive search and nearest neighbor. The progress description was limited to the outline and the next data-loading step because there was no running planner yet.

## 2026-12-08 · Repository and scope · Codex

I asked the model to create the GitHub repository, put the outline in the README and compare the A and A− requirements. I chose an A− target with a focus on a precise contract and tests that could detect a wrong algorithm. I asked to defer the implementation until a later session.

## 2026-12-12 · Implementation, evaluation and packaging · Codex

I asked Codex to implement the project using course methods, save it locally, test it and upload the repository files. Codex generated the Python modules, data queries, Streamlit interface, tests and documentation and ran the checks. The implementation uses a dictionary graph, a set of unvisited IDs and recursive search. The fixed start and open end give both solvers the same problem. The nine-stop cap limits the factorial work. The snapshot and background map were built from actual Overpass responses so the app could run offline.

During testing, Codex replaced the route selector with radio buttons because the Streamlit test runner could not replay the original control. An early UI test incorrectly assumed that every ramen match would contain the word in the cuisine field. The revised test checks both a name match and a cuisine match. Codex also temporarily substituted greedy for the exact method in a separate test process and verified that the four-stop counterexample failed. The submitted solver retains the exhaustive search.

## 2026-12-12 · Public link and interactive demo · Codex

I asked Codex to make the repository public and provide a link that the teaching team could open and that I could use to record my demonstration. Codex added the GitHub Pages interface, including the map, side-by-side comparison and a button to run the falsification test. I kept the local Streamlit app for offline use. The web interface uses Pyodide to reuse the Python search and route methods so that both versions use the same rules. Codex checked the public clone and exercised the browser interface, including an actual pytest run.

## 2026-12-12 · Demo recording and narration outline · Codex

I asked Codex to record the public planner and draft a timed English script. I used the screen recording and followed the outline when I recorded my own narration. The ramen search shows how the planner matches a place by cuisine. The five-stop example shows why choosing the nearest stop first can make the whole trip longer. I kept the four-stop test in the demo so viewers can see the specific condition that would disprove the shortest-route claim.

## 2026-12-12 · Final checks · Codex

I asked Codex to review my narrated video and check the submission against the final instructions. I kept my original recording because the explanation and the test result were clear. Codex cloned the public repository into an empty folder, installed the dependencies, loaded all 384 places and ran the 31 tests. It also checked the local Streamlit app and the public demo. A separate run that replaced exhaustive search with nearest neighbor in memory failed the four-stop test as expected. These checks required no changes to the algorithms.
