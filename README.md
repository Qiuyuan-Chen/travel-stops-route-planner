# Travel Stops and Route Planner

SI 507 Capstone project outline

This project will help users plan a day in Ann Arbor. Users will be able to find attractions and restaurants, select a few stops, and see a suggested visiting order.

## Project outline

1. **Load place data.** Use the [Overpass API](https://wiki.openstreetmap.org/wiki/Overpass_API) to get OpenStreetMap place names, coordinates, and available category tags for Ann Arbor.
2. **Find and choose stops.** Let users browse places by category, look up place details, and select the stops to visit.
3. **Compare routes.** Use exhaustive search as a baseline for small sets of stops and compare it with a nearest-neighbor method that visits the closest remaining stop. Use the same coordinate-based distance estimate for both. Compare the estimated total distance and how the two methods perform as the number of stops grows.

The route will be a suggested visit order based on estimated distances. It does not predict actual travel times.

## Current progress

The project scope and outline are in place. The first implementation step is to fetch a small sample of Ann Arbor places, load it in Python, and print the number of records loaded.
