"""Upsert merged temple records into PostgreSQL via SQLAlchemy."""

from __future__ import annotations

import json
import os
from typing import Any

from sqlalchemy import create_engine, text
from sqlalchemy.dialects.postgresql import insert as pg_insert

from pipeline import config as pipeline_config
from pipeline.dedup import fingerprint, merge_records, normalize_name, round_coord
from pipeline.tags import generate_tags

BATCH_SIZE = 500


def _load_jsonl(path: str) -> list[dict]:
    records = []
    if not os.path.exists(path):
        return records
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    records.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    return records


def _index_by_fingerprint(records: list[dict], key_fn) -> dict[tuple, dict]:
    """Group records by fingerprint, keeping first seen per key."""
    index: dict[tuple, dict] = {}
    for rec in records:
        fp = key_fn(rec)
        if fp[0]:  # skip unnamed records
            if fp not in index:
                index[fp] = rec
    return index


def build_merged_records(
    wikidata_path: str,
    osm_path: str,
    wikipedia_path: str,
) -> list[dict]:
    print("Loading raw data...")
    wd_records = _load_jsonl(wikidata_path)
    osm_records = _load_jsonl(osm_path)
    wp_records = _load_jsonl(wikipedia_path)

    print(f"  Wikidata: {len(wd_records)}, OSM: {len(osm_records)}, Wikipedia: {len(wp_records)}")

    # Index by fingerprint
    def wd_fp(r):
        return (normalize_name(r.get("name", "")), round_coord(r.get("latitude")), round_coord(r.get("longitude")))

    def osm_fp(r):
        return (normalize_name(r.get("name", "")), round_coord(r.get("lat")), round_coord(r.get("lon")))

    def wp_fp(r):
        return (normalize_name(r.get("name", "")), round_coord(r.get("latitude")), round_coord(r.get("longitude")))

    wd_index = _index_by_fingerprint(wd_records, wd_fp)
    osm_index = _index_by_fingerprint(osm_records, osm_fp)
    wp_index = _index_by_fingerprint(wp_records, wp_fp)

    # Collect all unique fingerprints
    all_fps: set[tuple] = set(wd_index.keys()) | set(osm_index.keys()) | set(wp_index.keys())
    print(f"  Unique fingerprints: {len(all_fps)}")

    merged: list[dict] = []
    for fp in all_fps:
        wd = wd_index.get(fp)
        osm = osm_index.get(fp)
        wp = wp_index.get(fp)
        record = merge_records(wp, wd, osm)

        # Generate tags
        record["tags"] = generate_tags(
            name=record.get("name"),
            deity=record.get("deity"),
            description=record.get("description"),
            significance=record.get("significance"),
            architectural_style=record.get("architectural_style"),
            year_built=record.get("year_built"),
            tradition=record.get("tradition"),
            state=record.get("state"),
            city=record.get("city"),
        )

        merged.append(record)

    return merged


def upsert_temples(records: list[dict], database_url: str):
    """Upsert records in batches. Idempotent."""
    # Use sync psycopg2 URL for loader (simpler than asyncpg for CLI)
    sync_url = database_url.replace("+asyncpg", "")
    engine = create_engine(sync_url)

    from sqlalchemy import Table, MetaData
    meta = MetaData()
    meta.reflect(bind=engine, only=["temples"])
    temples_table = meta.tables["temples"]

    inserted = 0
    updated = 0

    with engine.begin() as conn:
        for i in range(0, len(records), BATCH_SIZE):
            batch = records[i:i + BATCH_SIZE]
            rows = []
            for rec in batch:
                lat = rec.get("latitude")
                lon = rec.get("longitude")

                row: dict[str, Any] = {
                    "name": rec["name"] or "Unknown",
                    "deity": rec.get("deity"),
                    "location": rec.get("location") or rec.get("city"),
                    "city": rec.get("city"),
                    "state": rec.get("state") or "Unknown",
                    "district": rec.get("district"),
                    "description": rec.get("description"),
                    "image_url": rec.get("image_url") or "",
                    "image_urls": rec.get("image_urls") or [],
                    "history": rec.get("history"),
                    "significance": rec.get("significance"),
                    "architectural_style": rec.get("architectural_style"),
                    "year_built": rec.get("year_built"),
                    "tradition": rec.get("tradition"),
                    "governing_body": rec.get("governing_body"),
                    "website": rec.get("website"),
                    "festivals": rec.get("festivals") or [],
                    "tags": rec.get("tags") or [],
                    "wikipedia_title": rec.get("wikipedia_title"),
                    "wikipedia_url": rec.get("wikipedia_url"),
                    "wikidata_id": rec.get("wikidata_id"),
                    "osm_id": rec.get("osm_id"),
                    "source_ids": rec.get("source_ids") or {},
                    "name_normalized": rec.get("name_normalized", ""),
                    "lat_rounded": rec.get("lat_rounded"),
                    "lon_rounded": rec.get("lon_rounded"),
                }

                # Build PostGIS geography value
                if lat is not None and lon is not None:
                    row["coordinates"] = f"SRID=4326;POINT({lon} {lat})"

                rows.append(row)

            if not rows:
                continue

            # Split rows: records with coordinates vs without (different conflict targets)
            rows_with_coords = [r for r in rows if r.get("lat_rounded") is not None]
            rows_no_coords = [r for r in rows if r.get("lat_rounded") is None]

            update_set = lambda s: {  # noqa: E731
                "deity": s.excluded.deity,
                "description": s.excluded.description,
                "image_url": s.excluded.image_url,
                "image_urls": s.excluded.image_urls,
                "history": s.excluded.history,
                "significance": s.excluded.significance,
                "architectural_style": s.excluded.architectural_style,
                "year_built": s.excluded.year_built,
                "tradition": s.excluded.tradition,
                "website": s.excluded.website,
                "festivals": s.excluded.festivals,
                "tags": s.excluded.tags,
                "wikidata_id": s.excluded.wikidata_id,
                "osm_id": s.excluded.osm_id,
                "source_ids": s.excluded.source_ids,
                "updated_at": text("now()"),
            }

            if rows_with_coords:
                s = pg_insert(temples_table).values(rows_with_coords)
                s = s.on_conflict_do_update(
                    index_elements=["name_normalized", "lat_rounded", "lon_rounded"],
                    index_where=text("lat_rounded IS NOT NULL"),
                    set_=update_set(s),
                )
                conn.execute(s)

            if rows_no_coords:
                s = pg_insert(temples_table).values(rows_no_coords)
                s = s.on_conflict_do_update(
                    index_elements=["name_normalized"],
                    index_where=text("lat_rounded IS NULL"),
                    set_=update_set(s),
                )
                conn.execute(s)

            print(f"  Upserted batch {i // BATCH_SIZE + 1} ({len(rows)} rows)")

    print(f"Load complete.")


def seed_from_mock(mock_data: list[dict], database_url: str):
    """Seed DB from mockData.ts-compatible dicts (for dev)."""
    from pipeline.dedup import normalize_name, round_coord

    records = []
    for m in mock_data:
        lat = m.get("coordinates", {}).get("latitude") if m.get("coordinates") else None
        lon = m.get("coordinates", {}).get("longitude") if m.get("coordinates") else None
        records.append({
            "name": m["name"],
            "deity": m.get("deity", ""),
            "location": m.get("location", ""),
            "city": m.get("city", ""),
            "state": m.get("state", "Unknown"),
            "description": m.get("description", ""),
            "image_url": m.get("imageUrl", ""),
            "image_urls": [m["imageUrl"]] if m.get("imageUrl") else [],
            "tags": m.get("tags", []),
            "latitude": lat,
            "longitude": lon,
            "name_normalized": normalize_name(m["name"]),
            "lat_rounded": round_coord(lat),
            "lon_rounded": round_coord(lon),
            "source_ids": {"mock": m["id"]},
            "festivals": [],
        })
    upsert_temples(records, database_url)
