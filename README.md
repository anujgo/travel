# Direct Flights from Ahmedabad (AMD) — Google Map Overlay

Interactive Google Maps overlay of **56 non-stop destinations** (20 international, 36 domestic across 14 countries) from **Sardar Vallabhbhai Patel International Airport (AMD)**.

## 3 Ways to Use It

### 1. Official Google My Maps (Zero API Key, Full Native Google Maps UI)
Import the generated KML overlay directly into Google My Maps — you get native Google Maps pan/zoom, search, directions, clickable businesses/hotels/reviews, satellite/terrain, and automatic sync to your Google Maps mobile app (*You → Maps*):
1. Open [Google My Maps](https://www.google.com/maps/d/) and click **Create a new map**.
2. Click **Import** in the left layer panel.
3. Drop **`amd-direct-flights.kml`** for a single-click import (pins + curved great-circle flight arcs).
   - Or import the 3 files inside **`kml/`** as separate layers if you want individual toggle checkboxes for *International*, *Domestic*, and *Flight Routes*.

### 2. Instant Interactive Browser Map (`index.html`, Zero Setup)
Open **`index.html`** directly in your browser (double-click or `open index.html`):
- Uses **Google Maps visual tiles** (Map / Hybrid / Satellite / Terrain + OSM fallback) with smooth pan & zoom.
- Search by city, IATA code, country, or airline (`/` shortcut).
- Filter by International / Domestic / Region / Year-round vs. Seasonal / Airline.
- Toggle **Flight Arcs**, **IATA Codes**, and **Distance Rings** (1,000–7,500 km).
- Click any destination for flight time, distance, operating airlines, and 1-click links to **Google Maps** and **Google Flights**.

### 3. Official Google Maps JavaScript API Inside `index.html`
If you have a Google Maps JavaScript API key, click **Google Maps API** in the top-right corner of `index.html` (or open `index.html?gmaps_key=YOUR_KEY`) to switch live to the official Google Maps JS API with **Street View Pegman** and **clickable native Google POIs**.

## Updating Routes
Edit `data/destinations.json` and run:
```bash
python3 scripts/build_data_and_kml.py
```
This regenerates `data/destinations.js`, `amd-direct-flights.kml`, and the split KML files in `kml/`.
