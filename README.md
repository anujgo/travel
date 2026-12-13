# Travel Maps

Interactive travel & flight destination overlays hosted on GitHub Pages.

## Live Maps

- **Direct Flights from Ahmedabad (AMD):** https://anujgo.github.io/travel/from-amd/
  - **56 non-stop destinations** (20 international, 36 domestic across 14 countries) from Sardar Vallabhbhai Patel International Airport (AMD).
  - Works out of the box with Google Maps visual tiles (Map / Hybrid / Satellite / Terrain + OSM), search, region & airline filters, geodesic flight arcs, and distance rings.
  - Supports connecting a Google Maps JavaScript API key (`?gmaps_key=...` or top-right button) for native Street View Pegman and clickable Google POIs.
  - **Google My Maps KML download:** https://anujgo.github.io/travel/from-amd/amd-direct-flights.kml (plus split layers in `from-amd/kml/`).

## Updating AMD Routes
Edit `from-amd/data/destinations.json` and run:
```bash
python3 from-amd/scripts/build_data_and_kml.py
```
This regenerates `from-amd/data/destinations.js`, `from-amd/amd-direct-flights.kml`, and the split KML files in `from-amd/kml/`.
