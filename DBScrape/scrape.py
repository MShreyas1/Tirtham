"""Phase 2: Scrape individual temple Wikipedia pages into structured profiles."""

import re
import time
import requests

import config
from models import TempleProfile
from parse_infobox import extract_infobox, extract_first_paragraph, extract_section_text


session = requests.Session()
session.headers.update({"User-Agent": config.USER_AGENT})


def fetch_page_wikitext(title):
    """Fetch the wikitext content of a Wikipedia page, following redirects."""
    params = {
        "action": "parse",
        "page": title,
        "prop": "wikitext",
        "redirects": 1,
        "format": "json",
    }
    resp = session.get(config.WIKI_API, params=params)
    resp.raise_for_status()
    data = resp.json()

    if "error" in data:
        return None

    return data.get("parse", {}).get("wikitext", {}).get("*", "")


def fetch_page_metadata(title):
    """Fetch coordinates and image list for a page."""
    params = {
        "action": "query",
        "titles": title,
        "prop": "coordinates|images|pageimages",
        "piprop": "original",
        "imlimit": 20,
        "redirects": 1,
        "format": "json",
    }
    resp = session.get(config.WIKI_API, params=params)
    resp.raise_for_status()
    data = resp.json()

    pages = data.get("query", {}).get("pages", {})
    if not pages:
        return {}, None, []

    page = list(pages.values())[0]

    coords = None
    if "coordinates" in page:
        c = page["coordinates"][0]
        coords = (c.get("lat"), c.get("lon"))

    # Get the main page image URL
    main_image_url = None
    if "original" in page.get("pageimage", "") or "original" in (page.get("thumbnail") or {}):
        pass
    if "original" in page:
        main_image_url = page["original"].get("source")

    # Get image filenames
    images = []
    for img in page.get("images", []):
        fname = img.get("title", "")
        # Filter to likely temple photos (skip icons, maps, generic wikimedia assets)
        if any(skip in fname.lower() for skip in [
            "icon", "logo", "flag", "map", "commons-logo", "wiki", "stub",
            "padlock", "question_book", "edit-", "ambox", "symbol",
        ]):
            continue
        images.append(fname)

    return page, coords, images


def resolve_image_urls(file_titles, max_images=5):
    """Resolve Wikipedia File: titles to actual image URLs."""
    urls = []
    for title in file_titles[:max_images]:
        params = {
            "action": "query",
            "titles": title,
            "prop": "imageinfo",
            "iiprop": "url",
            "format": "json",
        }
        resp = session.get(config.WIKI_API, params=params)
        resp.raise_for_status()
        data = resp.json()

        pages = data.get("query", {}).get("pages", {})
        for page in pages.values():
            for info in page.get("imageinfo", []):
                url = info.get("url")
                if url:
                    urls.append(url)

        time.sleep(config.REQUEST_DELAY)

    return urls


def scrape_temple(title, state=None):
    """Build a full TempleProfile from a Wikipedia page title."""
    # Fetch wikitext
    wikitext = fetch_page_wikitext(title)
    if not wikitext:
        return None

    time.sleep(config.REQUEST_DELAY)

    # Fetch metadata (coords, images)
    _, coords, image_titles = fetch_page_metadata(title)
    time.sleep(config.REQUEST_DELAY)

    # Parse infobox
    infobox = extract_infobox(wikitext)

    # Extract text sections
    description = extract_first_paragraph(wikitext)
    history = extract_section_text(wikitext, "History")
    significance = extract_section_text(wikitext, "Significance")

    # Extract festivals from infobox or dedicated section
    festivals_raw = infobox.get("festivals", "") or infobox.get("festival", "")
    festivals = [f.strip() for f in re.split(r"[,;*\n]", festivals_raw) if f.strip()]
    if not festivals:
        fest_section = extract_section_text(wikitext, "Festivals")
        if fest_section:
            festivals = [fest_section[:200]]  # just store as a block

    # Resolve image URLs (limit to 5 to avoid excessive API calls)
    image_urls = resolve_image_urls(image_titles, max_images=5)

    # Clean deity field (may have * bullet separators from wiki lists)
    raw_deity = infobox.get("deity") or infobox.get("primary deity") or infobox.get("dedication")
    if raw_deity:
        # Replace " * " or standalone "*" with ", "
        raw_deity = re.sub(r"\s*\*\s*", ", ", raw_deity).strip(", ")

    # Build profile
    profile = TempleProfile(
        name=infobox.get("name") or infobox.get("temple_name") or title,
        wikipedia_title=title,
        wikipedia_url=f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}",
        main_deity=raw_deity,
        location_state=infobox.get("state") or state,
        location_city=infobox.get("location") or infobox.get("city"),
        location_district=infobox.get("district"),
        latitude=coords[0] if coords else None,
        longitude=coords[1] if coords else None,
        description=description,
        history=history,
        architectural_style=infobox.get("architecture") or infobox.get("architecture type")
            or infobox.get("architectural_style"),
        year_built=infobox.get("date built") or infobox.get("year built")
            or infobox.get("created") or infobox.get("founded"),
        significance=significance or infobox.get("significance"),
        festivals=festivals,
        image_urls=image_urls,
        website=infobox.get("website") or infobox.get("url"),
        tradition=infobox.get("tradition") or infobox.get("affiliation"),
        governing_body=infobox.get("governing_body") or infobox.get("governing body"),
        raw_infobox=infobox,
    )

    return profile
