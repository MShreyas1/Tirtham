"""Orchestrator: discover temples, then scrape profiles incrementally."""

import json
import os
import sys
import time

import config
from discover import discover_all_temples
from scrape import scrape_temple


def load_index():
    if os.path.exists(config.INDEX_FILE):
        with open(config.INDEX_FILE) as f:
            return json.load(f)
    return []


def save_index(index):
    with open(config.INDEX_FILE, "w") as f:
        json.dump(index, f, indent=2, ensure_ascii=False)


def save_profile(profile, state):
    """Append a profile to the state-level JSON file."""
    safe_state = state.lower().replace(" ", "_").replace(",", "")
    path = os.path.join(config.PROFILES_DIR, f"{safe_state}.json")

    profiles = []
    if os.path.exists(path):
        with open(path) as f:
            profiles = json.load(f)

    profiles.append(profile.to_dict())

    with open(path, "w") as f:
        json.dump(profiles, f, indent=2, ensure_ascii=False)


def run_discovery():
    """Run the discovery phase."""
    print("=" * 60)
    print("PHASE 1: Discovering temples from Wikipedia categories")
    print("=" * 60)
    return discover_all_temples()


def run_scraping(index, limit=None):
    """Run the scraping phase."""
    pending = [t for t in index if not t.get("scraped")]
    if limit:
        pending = pending[:limit]

    print(f"\n{'=' * 60}")
    print(f"PHASE 2: Scraping {len(pending)} temple profiles")
    print(f"{'=' * 60}")

    success = 0
    errors = 0

    for i, temple in enumerate(pending):
        title = temple["title"]
        state = temple.get("state", "unknown")
        print(f"\n[{i+1}/{len(pending)}] {title} ({state})")

        try:
            profile = scrape_temple(title, state=state)
            if profile:
                save_profile(profile, state)
                temple["scraped"] = True
                success += 1
                print(f"  -> {profile.name} | Deity: {profile.main_deity} | Images: {len(profile.image_urls)}")
            else:
                print(f"  -> SKIP: no content found")
                temple["scraped"] = True  # mark as scraped so we don't retry
                errors += 1
        except Exception as e:
            print(f"  -> ERROR: {e}")
            errors += 1

        # Save index after each temple (incremental progress)
        save_index(index)

    print(f"\n{'=' * 60}")
    print(f"Done! Success: {success}, Errors: {errors}")
    print(f"{'=' * 60}")


def main():
    os.makedirs(config.DATA_DIR, exist_ok=True)
    os.makedirs(config.PROFILES_DIR, exist_ok=True)

    # Parse args
    skip_discovery = "--scrape-only" in sys.argv
    limit = None
    for arg in sys.argv:
        if arg.startswith("--limit="):
            limit = int(arg.split("=")[1])

    # Phase 1: Discovery
    if not skip_discovery:
        index = run_discovery()
    else:
        index = load_index()
        if not index:
            print("No index found. Run without --scrape-only first.")
            return

    print(f"\nIndex contains {len(index)} temples")
    pending = sum(1 for t in index if not t.get("scraped"))
    print(f"Pending scrape: {pending}")

    if pending == 0:
        print("All temples already scraped!")
        return

    # Phase 2: Scraping
    run_scraping(index, limit=limit)


if __name__ == "__main__":
    main()
