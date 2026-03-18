"""Phase 1: Discover temple Wikipedia pages by walking category trees."""

import json
import os
import time
import requests

import config


session = requests.Session()
session.headers.update({"User-Agent": config.USER_AGENT})


def get_category_members(category, cmtype="page", recurse_subcats=True):
    """Fetch all pages (and optionally subcategory pages) from a Wikipedia category."""
    pages = []
    _fetch_pages(category, cmtype, pages, depth=0, max_depth=2 if recurse_subcats else 0)
    return pages


def _fetch_pages(category, cmtype, pages, depth, max_depth):
    """Recursively fetch category members."""
    # First get pages
    params = {
        "action": "query",
        "list": "categorymembers",
        "cmtitle": category,
        "cmtype": "page",
        "cmlimit": config.BATCH_SIZE,
        "format": "json",
    }

    while True:
        resp = session.get(config.WIKI_API, params=params)
        resp.raise_for_status()
        data = resp.json()

        for member in data.get("query", {}).get("categorymembers", []):
            # Skip "List of..." pages and non-article namespaces
            if member.get("ns", 0) != 0:
                continue
            if member["title"].startswith("List of"):
                continue
            pages.append({
                "title": member["title"],
                "pageid": member["pageid"],
                "category": category,
            })

        if "continue" in data:
            params["cmcontinue"] = data["continue"]["cmcontinue"]
            time.sleep(config.REQUEST_DELAY)
        else:
            break

    time.sleep(config.REQUEST_DELAY)

    # Then recurse into subcategories
    if depth < max_depth:
        subcat_params = {
            "action": "query",
            "list": "categorymembers",
            "cmtitle": category,
            "cmtype": "subcat",
            "cmlimit": config.BATCH_SIZE,
            "format": "json",
        }

        while True:
            resp = session.get(config.WIKI_API, params=subcat_params)
            resp.raise_for_status()
            data = resp.json()

            for member in data.get("query", {}).get("categorymembers", []):
                subcat_title = member["title"]
                print(f"  {'  ' * depth}-> subcategory: {subcat_title}")
                _fetch_pages(subcat_title, cmtype, pages, depth + 1, max_depth)

            if "continue" in data:
                subcat_params["cmcontinue"] = data["continue"]["cmcontinue"]
                time.sleep(config.REQUEST_DELAY)
            else:
                break

        time.sleep(config.REQUEST_DELAY)


def extract_state_from_category(category):
    """Extract state name from category title like 'Category:Hindu_temples_in_Tamil_Nadu'."""
    prefix = "Category:Hindu temples in "
    cat_clean = category.replace("_", " ")
    if prefix in cat_clean:
        return cat_clean.split(prefix)[-1]
    return None


def discover_all_temples():
    """Walk all state categories and build the temple index."""
    index_path = os.path.join(config.DATA_DIR, "temples_index.json")

    # Load existing index if present
    existing = {}
    if os.path.exists(index_path):
        with open(index_path) as f:
            for entry in json.load(f):
                existing[entry["title"]] = entry

    print(f"Existing index has {len(existing)} temples")

    for state_cat in config.STATE_CATEGORIES:
        state = extract_state_from_category(state_cat) or state_cat
        print(f"\nDiscovering temples in {state}...")

        pages = get_category_members(state_cat, recurse_subcats=True)
        new_count = 0

        for page in pages:
            if page["title"] not in existing:
                existing[page["title"]] = {
                    "title": page["title"],
                    "pageid": page["pageid"],
                    "state": state,
                    "scraped": False,
                }
                new_count += 1

        print(f"  Found {len(pages)} pages, {new_count} new")

        # Save incrementally after each state
        with open(index_path, "w") as f:
            json.dump(list(existing.values()), f, indent=2, ensure_ascii=False)

    print(f"\nTotal temples in index: {len(existing)}")
    return list(existing.values())


if __name__ == "__main__":
    discover_all_temples()
