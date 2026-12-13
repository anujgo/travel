#!/usr/bin/env python3
"""
Builds data/destinations.js and Google My Maps KML overlay files from data/destinations.json.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
DATA_JSON = ROOT / "data" / "destinations.json"
DATA_JS = ROOT / "data" / "destinations.js"
COMBINED_KML = ROOT / "amd-direct-flights.kml"
SPLIT_KML_DIR = ROOT / "kml"


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def great_circle_points(
    lat1: float, lng1: float, lat2: float, lng2: float, steps: int = 32
) -> list[tuple[float, float]]:
    """Return (lng, lat) coordinates interpolated along the spherical great circle."""
    p1, l1 = math.radians(lat1), math.radians(lng1)
    p2, l2 = math.radians(lat2), math.radians(lng2)

    x1, y1, z1 = math.cos(p1) * math.cos(l1), math.cos(p1) * math.sin(l1), math.sin(p1)
    x2, y2, z2 = math.cos(p2) * math.cos(l2), math.cos(p2) * math.sin(l2), math.sin(p2)

    dot = max(-1.0, min(1.0, x1 * x2 + y1 * y2 + z1 * z2))
    omega = math.acos(dot)
    if omega < 1e-6:
        return [(lng1, lat1), (lng2, lat2)]

    sin_omega = math.sin(omega)
    pts: list[tuple[float, float]] = []
    for i in range(steps + 1):
        t = i / steps
        a = math.sin((1 - t) * omega) / sin_omega
        b = math.sin(t * omega) / sin_omega
        x = a * x1 + b * x2
        y = a * y1 + b * y2
        z = a * z1 + b * z2
        lat = math.degrees(math.atan2(z, math.hypot(x, y)))
        lng = math.degrees(math.atan2(y, x))
        pts.append((round(lng, 5), round(lat, 5)))
    return pts


KML_STYLES = """    <Style id="originStyle">
      <IconStyle>
        <scale>1.35</scale>
        <Icon><href>https://maps.google.com/mapfiles/kml/paddle/ylw-stars.png</href></Icon>
      </IconStyle>
    </Style>
    <Style id="intlStyle">
      <IconStyle>
        <scale>1.1</scale>
        <Icon><href>https://maps.google.com/mapfiles/kml/paddle/red-circle.png</href></Icon>
      </IconStyle>
    </Style>
    <Style id="intlSeasonalStyle">
      <IconStyle>
        <scale>1.0</scale>
        <Icon><href>https://maps.google.com/mapfiles/kml/paddle/orange-circle.png</href></Icon>
      </IconStyle>
    </Style>
    <Style id="domStyle">
      <IconStyle>
        <scale>1.0</scale>
        <Icon><href>https://maps.google.com/mapfiles/kml/paddle/blu-circle.png</href></Icon>
      </IconStyle>
    </Style>
    <Style id="domSeasonalStyle">
      <IconStyle>
        <scale>0.95</scale>
        <Icon><href>https://maps.google.com/mapfiles/kml/paddle/purple-circle.png</href></Icon>
      </IconStyle>
    </Style>
    <Style id="intlArcStyle">
      <LineStyle>
        <color>b33543ea</color>
        <width>2.2</width>
      </LineStyle>
    </Style>
    <Style id="domArcStyle">
      <LineStyle>
        <color>99e8731a</color>
        <width>1.8</width>
      </LineStyle>
    </Style>"""


def make_origin_placemark(origin: dict, total: int, intl_count: int, dom_count: int) -> str:
    desc = (
        f"<b>{origin['airport']} ({origin['iata']})</b><br/>"
        f"Hub Origin — {origin['city']}, {origin['country']}<br/>"
        f"Direct Destinations: {total} ({intl_count} International, {dom_count} Domestic)"
    )
    return f"""      <Placemark>
        <name>{escape(origin['city'])} ({escape(origin['iata'])}) — Origin Hub</name>
        <description><![CDATA[{desc}]]></description>
        <styleUrl>#originStyle</styleUrl>
        <Point>
          <coordinates>{origin['lng']},{origin['lat']},0</coordinates>
        </Point>
      </Placemark>"""


def make_dest_placemark(dest: dict) -> str:
    schedule = "Seasonal / Periodic" if dest["seasonal"] else "Year-round Scheduled"
    if dest["type"] == "international":
        style = "#intlSeasonalStyle" if dest["seasonal"] else "#intlStyle"
    else:
        style = "#domSeasonalStyle" if dest["seasonal"] else "#domStyle"

    airlines_str = ", ".join(dest["airlines"])
    flights_url = f"https://www.google.com/travel/flights?q=Flights%20from%20AMD%20to%20{dest['iata']}%20nonstop"
    desc = (
        f"<b>{dest['airport']} ({dest['iata']})</b><br/>"
        f"Location: {dest['city']}, {dest['country']} ({dest['region']})<br/>"
        f"Flight Time: ~{dest['duration']} non-stop<br/>"
        f"Distance from AMD: {dest['distanceKm']:,} km ({dest['distanceMi']:,} mi)<br/>"
        f"Schedule: {schedule}<br/>"
        f"Airlines: {airlines_str}<br/>"
        f'<a href="{flights_url}">Search Direct Flights on Google Flights</a>'
    )
    return f"""      <Placemark>
        <name>{escape(dest['city'])} ({escape(dest['iata'])})</name>
        <description><![CDATA[{desc}]]></description>
        <styleUrl>{style}</styleUrl>
        <ExtendedData>
          <Data name="IATA"><value>{escape(dest['iata'])}</value></Data>
          <Data name="Airport"><value>{escape(dest['airport'])}</value></Data>
          <Data name="Country"><value>{escape(dest['country'])}</value></Data>
          <Data name="Region"><value>{escape(dest['region'])}</value></Data>
          <Data name="Type"><value>{escape(dest['type'].title())}</value></Data>
          <Data name="Schedule"><value>{escape(schedule)}</value></Data>
          <Data name="Flight Time"><value>{escape(dest['duration'])}</value></Data>
          <Data name="Distance (km)"><value>{dest['distanceKm']}</value></Data>
          <Data name="Airlines"><value>{escape(airlines_str)}</value></Data>
        </ExtendedData>
        <Point>
          <coordinates>{dest['lng']},{dest['lat']},0</coordinates>
        </Point>
      </Placemark>"""


def make_arc_placemark(origin: dict, dest: dict) -> str:
    pts = great_circle_points(origin["lat"], origin["lng"], dest["lat"], dest["lng"], steps=32)
    coords_str = " ".join(f"{lng},{lat},0" for lng, lat in pts)
    style = "#intlArcStyle" if dest["type"] == "international" else "#domArcStyle"
    airlines_str = ", ".join(dest["airlines"])
    desc = (
        f"<b>AMD → {dest['iata']} ({dest['city']})</b><br/>"
        f"Distance: {dest['distanceKm']:,} km • ~{dest['duration']} non-stop<br/>"
        f"Airlines: {airlines_str}"
    )
    return f"""      <Placemark>
        <name>AMD → {escape(dest['iata'])} ({escape(dest['city'])})</name>
        <description><![CDATA[{desc}]]></description>
        <styleUrl>{style}</styleUrl>
        <LineString>
          <tessellate>1</tessellate>
          <coordinates>{coords_str}</coordinates>
        </LineString>
      </Placemark>"""


def wrap_kml(doc_name: str, doc_desc: str, folders_xml: list[str]) -> str:
    body = "\n".join(folders_xml)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2">
  <Document>
    <name>{escape(doc_name)}</name>
    <description>{escape(doc_desc)}</description>
{KML_STYLES}
{body}
  </Document>
</kml>
"""


def make_folder(name: str, placemarks: list[str]) -> str:
    items = "\n".join(placemarks)
    return f"""    <Folder>
      <name>{escape(name)}</name>
{items}
    </Folder>"""


def main() -> None:
    raw = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    origin = raw["origin"]
    destinations = raw["destinations"]

    seen_iata = set()
    for d in destinations:
        if d["iata"] in seen_iata:
            raise ValueError(f"Duplicate IATA code: {d['iata']}")
        seen_iata.add(d["iata"])
        dist_km = round(haversine_km(origin["lat"], origin["lng"], d["lat"], d["lng"]))
        d["distanceKm"] = dist_km
        d["distanceMi"] = round(dist_km * 0.621371)

    intl = [d for d in destinations if d["type"] == "international"]
    dom = [d for d in destinations if d["type"] == "domestic"]

    # Write enriched JS data module (works cleanly over file:// without CORS issues)
    enriched = {
        "origin": origin,
        "updated": raw["updated"],
        "stats": {
            "total": len(destinations),
            "international": len(intl),
            "domestic": len(dom),
            "countries": len({d["country"] for d in destinations}),
        },
        "destinations": destinations,
    }
    DATA_JS.write_text(
        "// Auto-generated by scripts/build_data_and_kml.py from data/destinations.json\n"
        f"window.AMD_FLIGHTS_DATA = {json.dumps(enriched, indent=2)};\n",
        encoding="utf-8",
    )

    origin_pm = make_origin_placemark(origin, len(destinations), len(intl), len(dom))
    intl_pms = [make_dest_placemark(d) for d in intl]
    dom_pms = [make_dest_placemark(d) for d in dom]
    intl_arcs = [make_arc_placemark(origin, d) for d in intl]
    dom_arcs = [make_arc_placemark(origin, d) for d in dom]

    # 1. Combined KML for 1-click Google My Maps import
    combined = wrap_kml(
        "Direct Flights from Ahmedabad (AMD)",
        f"All {len(destinations)} non-stop destinations from Sardar Vallabhbhai Patel International Airport (AMD): {len(intl)} international and {len(dom)} domestic.",
        [
            make_folder("Origin Hub (AMD)", [origin_pm]),
            make_folder(f"International Destinations ({len(intl)})", intl_pms),
            make_folder(f"Domestic Destinations ({len(dom)})", dom_pms),
            make_folder(f"International Flight Routes ({len(intl)})", intl_arcs),
            make_folder(f"Domestic Flight Routes ({len(dom)})", dom_arcs),
        ],
    )
    COMBINED_KML.write_text(combined, encoding="utf-8")

    # 2. Split KMLs for separate toggleable layers in Google My Maps
    SPLIT_KML_DIR.mkdir(parents=True, exist_ok=True)
    (SPLIT_KML_DIR / "1-international-destinations.kml").write_text(
        wrap_kml(
            "AMD International Direct Destinations",
            f"Origin AMD + {len(intl)} direct international destinations.",
            [make_folder("International Destinations", [origin_pm, *intl_pms])],
        ),
        encoding="utf-8",
    )
    (SPLIT_KML_DIR / "2-domestic-destinations.kml").write_text(
        wrap_kml(
            "AMD Domestic Direct Destinations",
            f"{len(dom)} direct domestic destinations across India from AMD.",
            [make_folder("Domestic Destinations", dom_pms)],
        ),
        encoding="utf-8",
    )
    (SPLIT_KML_DIR / "3-flight-routes.kml").write_text(
        wrap_kml(
            "AMD Direct Flight Routes (Great-Circle Arcs)",
            f"All {len(destinations)} geodesic flight arcs from Ahmedabad (AMD).",
            [
                make_folder("International Routes", intl_arcs),
                make_folder("Domestic Routes", dom_arcs),
            ],
        ),
        encoding="utf-8",
    )

    print(
        f"Generated {DATA_JS.name}, {COMBINED_KML.name}, and 3 split KML files in kml/ "
        f"({len(destinations)} destinations: {len(intl)} intl, {len(dom)} dom, "
        f"{enriched['stats']['countries']} countries)."
    )


if __name__ == "__main__":
    main()
