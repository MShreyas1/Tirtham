"""OpenStreetMap Overpass API scraper for Hindu places of worship in India."""

import json
import time

import requests

from pipeline import config

session = requests.Session()
session.headers.update({"User-Agent": config.USER_AGENT})

# India bounding box: S, W, N, E
INDIA_BBOX = (6.5, 68.0, 35.7, 97.4)

OVERPASS_QUERY = """
[out:json][timeout:180];
(
  nwr["amenity"="place_of_worship"]["religion"="hindu"]
      ({south},{west},{north},{east});
);
out center tags;
""".strip()


def _element_to_record(element: dict) -> dict | None:
    tags = element.get("tags", {})
    name = tags.get("name") or tags.get("name:en")
    if not name:
        return None

    # Get coordinates (nodes have lat/lon; ways/relations have center)
    if element["type"] == "node":
        lat = element.get("lat")
        lon = element.get("lon")
    else:
        center = element.get("center", {})
        lat = center.get("lat")
        lon = center.get("lon")

    return {
        "osm_id": f"{element['type'][0]}{element['id']}",  # n123, w456, r789
        "name": name,
        "lat": lat,
        "lon": lon,
        "website": tags.get("website") or tags.get("contact:website"),
        "addr_city": tags.get("addr:city"),
        "addr_state": tags.get("addr:state"),
    }


def run_osm_scraper(output_path: str = None):
    output_path = output_path or config.OSM_RAW
    south, west, north, east = INDIA_BBOX

    query = OVERPASS_QUERY.format(south=south, west=west, north=north, east=east)
    print("Querying Overpass API (this may take ~30 min)...")

    resp = session.post(
        config.OVERPASS_API,
        data={"data": query},
        timeout=1800,  # 30 min
    )
    resp.raise_for_status()
    data = resp.json()

    elements = data.get("elements", [])
    print(f"Got {len(elements)} elements from OSM")

    written = 0
    with open(output_path, "w") as f:
        for element in elements:
            record = _element_to_record(element)
            if record:
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
                written += 1

    print(f"Wrote {written} records to {output_path}")
