"""Wikipedia scraper — migrated verbatim from DBScrape/ with import path fixes."""

import json
import os
import re
import time

import requests

from pipeline import config

# Inline the parse_infobox utilities (same logic as DBScrape/parse_infobox.py)

def extract_infobox(wikitext):
    patterns = [
        r"\{\{Infobox Hindu temple",
        r"\{\{Infobox temple",
        r"\{\{Infobox religious building",
        r"\{\{Infobox mandir",
    ]
    start = -1
    for pattern in patterns:
        match = re.search(pattern, wikitext, re.IGNORECASE)
        if match:
            start = match.start()
            break
    if start == -1:
        return {}
    depth = 0
    i = start
    while i < len(wikitext):
        if wikitext[i:i+2] == "{{":
            depth += 1
            i += 2
        elif wikitext[i:i+2] == "}}":
            depth -= 1
            if depth == 0:
                return _parse_infobox_text(wikitext[start:i+2])
            i += 2
        else:
            i += 1
    return {}


def _parse_infobox_text(text):
    result = {}
    parts = re.split(r"\n\s*\|", text)
    for part in parts[1:]:
        if "=" not in part:
            continue
        key, _, value = part.partition("=")
        key = key.strip().lower()
        value = _strip_wiki_markup(value.strip())
        if value:
            result[key] = value
    return result


def _strip_wiki_markup(text):
    if not text:
        return ""
    text = re.sub(r"<ref[^>]*>.*?</ref>", "", text, flags=re.DOTALL)
    text = re.sub(r"<ref[^/]*/\s*>", "", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = text.replace("'''", "").replace("''", "")
    text = re.sub(r"\[\[[^|\]]*\|([^\]]+)\]\]", r"\1", text)
    text = re.sub(r"\[\[([^\]]+)\]\]", r"\1", text)
    text = re.sub(r"\[https?://\S+\s+([^\]]+)\]", r"\1", text)
    text = re.sub(r"\[https?://\S+\]", "", text)
    text = re.sub(r"\{\{convert\|(\d+)\|([^|}\]]+)[^}]*\}\}", r"\1 \2", text, flags=re.IGNORECASE)
    text = re.sub(r"\{\{Plainlist\|", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\{\{nowrap\|([^}]+)\}\}", r"\1", text, flags=re.IGNORECASE)
    url_match = re.search(r"\{\{URL\|([^|}]+)", text, re.IGNORECASE)
    if url_match:
        text = re.sub(r"\{\{URL\|[^}]*\}\}", url_match.group(1), text, flags=re.IGNORECASE)
    text = re.sub(r"\{\{[^}]*\}\}", "", text)
    text = text.replace("{{", "").replace("}}", "")
    text = re.sub(r"\s+", " ", text).strip()
    text = text.strip("|*# ")
    return text


def _remove_nested_templates(text):
    result = []
    depth = 0
    i = 0
    while i < len(text):
        if text[i:i+2] == "{{":
            depth += 1
            i += 2
        elif text[i:i+2] == "}}":
            depth = max(0, depth - 1)
            i += 2
        else:
            if depth == 0:
                result.append(text[i])
            i += 1
    return "".join(result)


def _extract_first_paragraph(wikitext):
    parts = re.split(r"\n==", wikitext, maxsplit=1)
    intro = parts[0]
    intro = _remove_nested_templates(intro)
    intro = re.sub(r"\[\[File:[^\]]*\]\]", "", intro, flags=re.IGNORECASE)
    intro = re.sub(r"\[\[Image:[^\]]*\]\]", "", intro, flags=re.IGNORECASE)
    intro = re.sub(r"\[\[Category:[^\]]*\]\]", "", intro, flags=re.IGNORECASE)
    intro = _strip_wiki_markup(intro)
    paragraphs = [p.strip() for p in intro.split("\n\n") if p.strip()]
    for p in paragraphs:
        if len(p) > 50:
            return p
    return paragraphs[0] if paragraphs else None


def _extract_section_text(wikitext, section_name):
    pattern = rf"\n==\s*{re.escape(section_name)}\s*==\s*\n(.*?)(?=\n==|\Z)"
    match = re.search(pattern, wikitext, re.DOTALL | re.IGNORECASE)
    if not match:
        return None
    text = match.group(1)
    text = re.sub(r"===+[^=]+=+", "", text)
    text = _strip_wiki_markup(text)
    return text.strip() if text.strip() else None


# HTTP session
session = requests.Session()
session.headers.update({"User-Agent": config.USER_AGENT})


def fetch_page_wikitext(title):
    params = {
        "action": "parse", "page": title, "prop": "wikitext",
        "redirects": 1, "format": "json",
    }
    resp = session.get(config.WIKI_API, params=params)
    resp.raise_for_status()
    data = resp.json()
    if "error" in data:
        return None
    return data.get("parse", {}).get("wikitext", {}).get("*", "")


def fetch_page_metadata(title):
    params = {
        "action": "query", "titles": title,
        "prop": "coordinates|images|pageimages",
        "piprop": "original", "imlimit": 20,
        "redirects": 1, "format": "json",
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
    images = []
    for img in page.get("images", []):
        fname = img.get("title", "")
        if any(skip in fname.lower() for skip in [
            "icon", "logo", "flag", "map", "commons-logo", "wiki", "stub",
            "padlock", "question_book", "edit-", "ambox", "symbol",
        ]):
            continue
        images.append(fname)
    return page, coords, images


def resolve_image_urls(file_titles, max_images=5):
    urls = []
    for title in file_titles[:max_images]:
        params = {
            "action": "query", "titles": title, "prop": "imageinfo",
            "iiprop": "url", "format": "json",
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
    """Build a full temple dict from a Wikipedia page title."""
    wikitext = fetch_page_wikitext(title)
    if not wikitext:
        return None
    time.sleep(config.REQUEST_DELAY)

    _, coords, image_titles = fetch_page_metadata(title)
    time.sleep(config.REQUEST_DELAY)

    infobox = extract_infobox(wikitext)
    description = _extract_first_paragraph(wikitext)
    history = _extract_section_text(wikitext, "History")
    significance = _extract_section_text(wikitext, "Significance")

    festivals_raw = infobox.get("festivals", "") or infobox.get("festival", "")
    festivals = [f.strip() for f in re.split(r"[,;*\n]", festivals_raw) if f.strip()]
    if not festivals:
        fest_section = _extract_section_text(wikitext, "Festivals")
        if fest_section:
            festivals = [fest_section[:200]]

    image_urls = resolve_image_urls(image_titles, max_images=5)

    raw_deity = (
        infobox.get("deity") or infobox.get("primary deity") or infobox.get("dedication")
    )
    if raw_deity:
        raw_deity = re.sub(r"\s*\*\s*", ", ", raw_deity).strip(", ")

    return {
        "name": infobox.get("name") or infobox.get("temple_name") or title,
        "wikipedia_title": title,
        "wikipedia_url": f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}",
        "main_deity": raw_deity,
        "location_state": infobox.get("state") or state,
        "location_city": infobox.get("location") or infobox.get("city"),
        "location_district": infobox.get("district"),
        "latitude": coords[0] if coords else None,
        "longitude": coords[1] if coords else None,
        "description": description,
        "history": history,
        "architectural_style": (
            infobox.get("architecture") or infobox.get("architecture type")
            or infobox.get("architectural_style")
        ),
        "year_built": (
            infobox.get("date built") or infobox.get("year built")
            or infobox.get("created") or infobox.get("founded")
        ),
        "significance": significance or infobox.get("significance"),
        "festivals": festivals,
        "image_urls": image_urls,
        "website": infobox.get("website") or infobox.get("url"),
        "tradition": infobox.get("tradition") or infobox.get("affiliation"),
        "governing_body": infobox.get("governing_body") or infobox.get("governing body"),
    }


def run_wikipedia_scraper(output_path: str = None, index_path: str = None):
    """
    Scrape Wikipedia titles sourced from the Wikidata step.
    Resumable: skips titles already present in output_path.
    """
    output_path = output_path or config.WIKIPEDIA_RAW
    index_path = index_path or config.WIKIDATA_RAW

    # Load already-scraped titles
    done: set[str] = set()
    if os.path.exists(output_path):
        with open(output_path) as f:
            for line in f:
                try:
                    rec = json.loads(line)
                    if rec.get("wikipedia_title"):
                        done.add(rec["wikipedia_title"])
                except json.JSONDecodeError:
                    pass

    print(f"Already scraped: {len(done)} temples")

    # Load titles from Wikidata output
    titles: list[tuple[str, str | None]] = []
    if os.path.exists(index_path):
        with open(index_path) as f:
            for line in f:
                try:
                    rec = json.loads(line)
                    title = rec.get("wikipedia_title")
                    state = rec.get("state")
                    if title and title not in done:
                        titles.append((title, state))
                except json.JSONDecodeError:
                    pass

    print(f"Titles to scrape: {len(titles)}")

    with open(output_path, "a") as out:
        for i, (title, state) in enumerate(titles):
            print(f"[{i+1}/{len(titles)}] {title}")
            try:
                profile = scrape_temple(title, state=state)
                if profile:
                    out.write(json.dumps(profile, ensure_ascii=False) + "\n")
                    out.flush()
            except Exception as e:
                print(f"  ERROR: {e}")
            time.sleep(config.REQUEST_DELAY)
