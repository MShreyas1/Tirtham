"""Wikidata SPARQL scraper for Hindu temples in India."""

import json
import time

import requests

from pipeline import config

session = requests.Session()
session.headers.update({
    "User-Agent": config.USER_AGENT,
    "Accept": "application/sparql-results+json",
})

SPARQL_QUERY = """
SELECT DISTINCT
  ?temple ?templeLabel ?stateLabel ?deityLabel ?image ?article ?lat ?lon
WHERE {
  ?temple wdt:P31/wdt:P279* wd:Q842402 .   # instance of Hindu temple (or subclass)
  ?temple wdt:P17 wd:Q668 .                  # country = India
  OPTIONAL { ?temple wdt:P131 ?state .
             ?state wdt:P31/wdt:P279* wd:Q13390 }   # located in Indian state
  OPTIONAL { ?temple wdt:P825 ?deity }       # dedicated to
  OPTIONAL { ?temple wdt:P18 ?image }        # image
  OPTIONAL { ?temple wdt:P625 ?coord .
             BIND(geof:latitude(?coord) AS ?lat)
             BIND(geof:longitude(?coord) AS ?lon) }
  OPTIONAL {
    ?article schema:about ?temple ;
             schema:isPartOf <https://en.wikipedia.org/> .
  }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" }
}
LIMIT 10000
"""


def _sparql_to_record(row: dict) -> dict:
    def val(key):
        return row.get(key, {}).get("value")

    wikidata_id = val("temple")
    if wikidata_id:
        wikidata_id = wikidata_id.split("/")[-1]  # Q12345

    article = val("article")
    wikipedia_title = None
    if article:
        wikipedia_title = article.split("/wiki/")[-1].replace("_", " ")

    lat = val("lat")
    lon = val("lon")

    return {
        "wikidata_id": wikidata_id,
        "name": val("templeLabel"),
        "state": val("stateLabel"),
        "deity": val("deityLabel"),
        "image_url": val("image"),
        "wikipedia_title": wikipedia_title,
        "wikipedia_url": article,
        "latitude": float(lat) if lat else None,
        "longitude": float(lon) if lon else None,
    }


def run_wikidata_scraper(output_path: str = None):
    output_path = output_path or config.WIKIDATA_RAW

    print("Querying Wikidata SPARQL endpoint...")
    resp = session.get(
        config.WIKIDATA_SPARQL,
        params={"query": SPARQL_QUERY, "format": "json"},
        timeout=120,
    )
    resp.raise_for_status()
    data = resp.json()

    bindings = data.get("results", {}).get("bindings", [])
    print(f"Got {len(bindings)} results from Wikidata")

    with open(output_path, "w") as f:
        for row in bindings:
            record = _sparql_to_record(row)
            if record.get("name"):
                f.write(json.dumps(record, ensure_ascii=False) + "\n")

    print(f"Wrote {len(bindings)} records to {output_path}")
