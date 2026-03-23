"""Pipeline CLI: python -m pipeline.run --steps=all"""

import argparse
import os
import sys

# Ensure backend/ is on sys.path when run as `python -m pipeline.run`
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))


MOCK_TEMPLES = [
    {
        "id": "1", "name": "Meenakshi Amman Temple", "deity": "Goddess Meenakshi",
        "location": "Madurai", "city": "Madurai", "state": "Tamil Nadu",
        "description": "A historic Hindu temple located on the southern bank of the Vaigai River.",
        "imageUrl": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/3b/Madurai_Meenakshi_Amman_Temple.jpg/800px-Madurai_Meenakshi_Amman_Temple.jpg",
        "tags": ["Ancient", "Dravidian Architecture", "Must Visit"],
    },
    {
        "id": "2", "name": "Brihadeeswarar Temple", "deity": "Lord Shiva",
        "location": "Thanjavur", "city": "Thanjavur", "state": "Tamil Nadu",
        "description": "A UNESCO World Heritage Site built by Raja Raja Chola I.",
        "imageUrl": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/07/Thanjavur_Brihadeeswarar_Temple.jpg/800px-Thanjavur_Brihadeeswarar_Temple.jpg",
        "tags": ["UNESCO", "Chola Dynasty", "Architecture"],
    },
    {
        "id": "3", "name": "Jagannath Temple", "deity": "Lord Jagannath",
        "location": "Puri", "city": "Puri", "state": "Odisha",
        "description": "One of the Char Dham pilgrimage sites for Hindus.",
        "imageUrl": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e5/Jagannath_Temple_Puri.jpg/800px-Jagannath_Temple_Puri.jpg",
        "tags": ["Char Dham", "Rath Yatra", "Pilgrimage"],
    },
    {
        "id": "4", "name": "Kashi Vishwanath Temple", "deity": "Lord Shiva",
        "location": "Varanasi", "city": "Varanasi", "state": "Uttar Pradesh",
        "description": "One of the most famous Hindu temples dedicated to Lord Shiva.",
        "imageUrl": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/2b/Kashi_Vishwanath_Temple.jpg/800px-Kashi_Vishwanath_Temple.jpg",
        "tags": ["Jyotirlinga", "Holy City", "Ancient"],
    },
    {
        "id": "5", "name": "Tirupati Balaji Temple", "deity": "Lord Venkateswara",
        "location": "Tirumala", "city": "Tirupati", "state": "Andhra Pradesh",
        "description": "The richest and most visited temple in the world.",
        "imageUrl": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/3a/Tirumala_090615.jpg/800px-Tirumala_090615.jpg",
        "tags": ["Most Visited", "Vaishnava", "Hill Temple"],
    },
    {
        "id": "6", "name": "Somnath Temple", "deity": "Lord Shiva",
        "location": "Prabhas Patan", "city": "Veraval", "state": "Gujarat",
        "description": "The first among the twelve Jyotirlinga shrines of Lord Shiva.",
        "imageUrl": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5c/Somnath_temple.jpg/800px-Somnath_temple.jpg",
        "tags": ["Jyotirlinga", "Coastal", "Historic"],
    },
]


def get_db_url() -> str:
    return os.environ.get(
        "DATABASE_URL",
        "postgresql+asyncpg://tirtham:tirtham_dev@localhost:5432/tirtham",
    )


def step_wikidata():
    from pipeline.scrapers.wikidata import run_wikidata_scraper
    print("=== Step: wikidata ===")
    run_wikidata_scraper()


def step_osm():
    from pipeline.scrapers.osm import run_osm_scraper
    print("=== Step: osm ===")
    run_osm_scraper()


def step_wikipedia():
    from pipeline.scrapers.wikipedia import run_wikipedia_scraper
    print("=== Step: wikipedia ===")
    run_wikipedia_scraper()


def step_load():
    from pipeline import config as pc
    from pipeline.loaders.db_loader import build_merged_records, upsert_temples
    print("=== Step: load ===")
    records = build_merged_records(pc.WIKIDATA_RAW, pc.OSM_RAW, pc.WIKIPEDIA_RAW)
    upsert_temples(records, get_db_url())


def step_seed_mock():
    from pipeline.loaders.db_loader import seed_from_mock
    print("=== Step: seed_mock ===")
    seed_from_mock(MOCK_TEMPLES, get_db_url())


STEPS = {
    "wikidata": step_wikidata,
    "osm": step_osm,
    "wikipedia": step_wikipedia,
    "load": step_load,
    "seed_mock": step_seed_mock,
}

ALL_STEPS = ["wikidata", "osm", "wikipedia", "load"]


def main():
    parser = argparse.ArgumentParser(description="Tirtham data pipeline")
    parser.add_argument(
        "--steps",
        default="all",
        help="Comma-separated steps: wikidata,osm,wikipedia,load,seed_mock or 'all'",
    )
    args = parser.parse_args()

    steps_str = args.steps.strip()
    if steps_str == "all":
        steps = ALL_STEPS
    else:
        steps = [s.strip() for s in steps_str.split(",")]

    for step in steps:
        if step not in STEPS:
            print(f"Unknown step: {step}. Available: {', '.join(STEPS)}")
            sys.exit(1)
        STEPS[step]()

    print("Pipeline complete.")


if __name__ == "__main__":
    main()
