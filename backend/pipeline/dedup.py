"""Fingerprinting and merge logic for deduplication across data sources."""

from __future__ import annotations

import re
from typing import Any


def normalize_name(name: str) -> str:
    """Lowercase, strip punctuation, collapse whitespace."""
    name = name.lower()
    name = re.sub(r"[^\w\s]", "", name)
    name = re.sub(r"\s+", " ", name).strip()
    return name


def round_coord(value: float | None, decimals: int = 4) -> float | None:
    if value is None:
        return None
    return round(float(value), decimals)


def fingerprint(record: dict) -> tuple[str, float | None, float | None]:
    """Return (name_normalized, lat_rounded, lon_rounded)."""
    name = normalize_name(record.get("name", ""))
    lat = round_coord(record.get("latitude") or record.get("lat"))
    lon = round_coord(record.get("longitude") or record.get("lon") or record.get("lng"))
    return name, lat, lon


def _first_non_none(*values) -> Any:
    for v in values:
        if v is not None and v != "" and v != [] and v != {}:
            return v
    return None


def merge_records(wikipedia: dict | None, wikidata: dict | None, osm: dict | None) -> dict:
    """
    Merge three source records into one, with field-level priority:
    - Text fields: Wikipedia > Wikidata > OSM
    - Structured/coordinates: Wikidata > Wikipedia > OSM
    - Website/coordinates fallback: OSM
    """
    wp = wikipedia or {}
    wd = wikidata or {}
    osm_r = osm or {}

    # Coordinates: prefer Wikidata (most accurate for temples), then Wikipedia, then OSM
    latitude = _first_non_none(
        wd.get("latitude"), wp.get("latitude"), osm_r.get("lat")
    )
    longitude = _first_non_none(
        wd.get("longitude"), wp.get("longitude"), osm_r.get("lon")
    )

    # Image: Wikidata commons image is usually higher quality
    image_url = _first_non_none(wd.get("image_url"), wp.get("image_urls", [None])[0] if wp.get("image_urls") else None)
    image_urls = wp.get("image_urls") or []
    if image_url and image_url not in image_urls:
        image_urls = [image_url] + image_urls

    # Collect source IDs
    source_ids: dict = {}
    if wd.get("wikidata_id"):
        source_ids["wikidata"] = wd["wikidata_id"]
    if osm_r.get("osm_id"):
        source_ids["osm"] = osm_r["osm_id"]
    if wp.get("wikipedia_title"):
        source_ids["wikipedia"] = wp["wikipedia_title"]

    merged = {
        "name": _first_non_none(wp.get("name"), wd.get("name"), osm_r.get("name")),
        "deity": _first_non_none(wd.get("deity"), wp.get("main_deity")),
        "location": _first_non_none(wp.get("location_city"), wd.get("city"), osm_r.get("addr_city")),
        "city": _first_non_none(wp.get("location_city"), wd.get("city"), osm_r.get("addr_city")),
        "state": _first_non_none(wp.get("location_state"), wd.get("state"), osm_r.get("addr_state")),
        "district": _first_non_none(wp.get("location_district")),
        "description": _first_non_none(wp.get("description")),
        "image_url": image_url or "",
        "image_urls": image_urls,
        "history": _first_non_none(wp.get("history")),
        "significance": _first_non_none(wp.get("significance")),
        "architectural_style": _first_non_none(wp.get("architectural_style")),
        "year_built": _first_non_none(wp.get("year_built")),
        "tradition": _first_non_none(wp.get("tradition")),
        "governing_body": _first_non_none(wp.get("governing_body")),
        "festivals": wp.get("festivals") or [],
        "website": _first_non_none(wp.get("website"), wd.get("website"), osm_r.get("website")),
        "latitude": latitude,
        "longitude": longitude,
        "wikipedia_title": _first_non_none(wp.get("wikipedia_title"), wd.get("wikipedia_title")),
        "wikipedia_url": _first_non_none(wp.get("wikipedia_url"), wd.get("wikipedia_url")),
        "wikidata_id": wd.get("wikidata_id"),
        "osm_id": osm_r.get("osm_id"),
        "source_ids": source_ids,
    }

    # Ensure state is not None (required column)
    if not merged["state"]:
        merged["state"] = "Unknown"

    # Add fingerprint fields
    merged["name_normalized"] = normalize_name(merged["name"] or "")
    merged["lat_rounded"] = round_coord(latitude)
    merged["lon_rounded"] = round_coord(longitude)

    return merged
