"""Parse Wikipedia infobox wikitext into a structured dict."""

import re


def extract_infobox(wikitext):
    """Find and extract the Hindu temple infobox from wikitext."""
    # Look for {{Infobox Hindu temple or {{Infobox temple or {{Infobox religious building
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

    # Find the matching closing braces using brace-depth counting
    depth = 0
    i = start
    while i < len(wikitext):
        if wikitext[i:i+2] == "{{":
            depth += 1
            i += 2
        elif wikitext[i:i+2] == "}}":
            depth -= 1
            if depth == 0:
                infobox_text = wikitext[start:i+2]
                return parse_infobox_text(infobox_text)
            i += 2
        else:
            i += 1

    return {}


def parse_infobox_text(text):
    """Parse infobox text into key-value pairs."""
    result = {}

    # Split on newline-pipe pattern to get key=value pairs
    # Skip the first part (template name)
    parts = re.split(r"\n\s*\|", text)

    for part in parts[1:]:  # skip template declaration
        if "=" not in part:
            continue
        key, _, value = part.partition("=")
        key = key.strip().lower()
        value = value.strip()

        # Clean up the value
        value = strip_wiki_markup(value)
        if value:
            result[key] = value

    return result


def strip_wiki_markup(text):
    """Remove common wiki markup from a string."""
    if not text:
        return ""

    # Remove <ref>...</ref> and <ref ... />
    text = re.sub(r"<ref[^>]*>.*?</ref>", "", text, flags=re.DOTALL)
    text = re.sub(r"<ref[^/]*/\s*>", "", text)

    # Remove HTML tags
    text = re.sub(r"<[^>]+>", "", text)

    # Remove bold/italic wiki markup
    text = text.replace("'''", "").replace("''", "")

    # Handle [[link|display]] -> display, [[link]] -> link
    text = re.sub(r"\[\[[^|\]]*\|([^\]]+)\]\]", r"\1", text)
    text = re.sub(r"\[\[([^\]]+)\]\]", r"\1", text)

    # Remove external links [url text] -> text
    text = re.sub(r"\[https?://\S+\s+([^\]]+)\]", r"\1", text)
    text = re.sub(r"\[https?://\S+\]", "", text)

    # Remove {{convert|...}} -> just the first number + unit
    text = re.sub(r"\{\{convert\|(\d+)\|([^|}\]]+)[^}]*\}\}", r"\1 \2", text, flags=re.IGNORECASE)

    # Remove {{Plainlist|...}} -> contents
    text = re.sub(r"\{\{Plainlist\|", "", text, flags=re.IGNORECASE)

    # Remove {{nowrap|...}} -> contents
    text = re.sub(r"\{\{nowrap\|([^}]+)\}\}", r"\1", text, flags=re.IGNORECASE)

    # Remove {{URL|...}} -> url
    url_match = re.search(r"\{\{URL\|([^|}]+)", text, re.IGNORECASE)
    if url_match:
        text = re.sub(r"\{\{URL\|[^}]*\}\}", url_match.group(1), text, flags=re.IGNORECASE)

    # Remove remaining {{ ... }}
    text = re.sub(r"\{\{[^}]*\}\}", "", text)

    # Remove remaining braces
    text = text.replace("{{", "").replace("}}", "")

    # Clean up whitespace
    text = re.sub(r"\s+", " ", text).strip()

    # Remove leading/trailing pipes and bullets
    text = text.strip("|*# ")

    return text


def _remove_nested_templates(text):
    """Remove all {{...}} templates, handling nesting."""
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


def extract_first_paragraph(wikitext):
    """Extract the first paragraph (intro text before any section heading)."""
    # Split on first == heading
    parts = re.split(r"\n==", wikitext, maxsplit=1)
    intro = parts[0]

    # Remove nested templates (infoboxes, etc.)
    intro = _remove_nested_templates(intro)

    # Remove files and categories
    intro = re.sub(r"\[\[File:[^\]]*\]\]", "", intro, flags=re.IGNORECASE)
    intro = re.sub(r"\[\[Image:[^\]]*\]\]", "", intro, flags=re.IGNORECASE)
    intro = re.sub(r"\[\[Category:[^\]]*\]\]", "", intro, flags=re.IGNORECASE)

    # Strip wiki markup
    intro = strip_wiki_markup(intro)

    # Get first meaningful paragraph
    paragraphs = [p.strip() for p in intro.split("\n\n") if p.strip()]
    for p in paragraphs:
        if len(p) > 50:  # skip short fragments
            return p

    return paragraphs[0] if paragraphs else None


def extract_section_text(wikitext, section_name):
    """Extract text from a named section."""
    pattern = rf"\n==\s*{re.escape(section_name)}\s*==\s*\n(.*?)(?=\n==|\Z)"
    match = re.search(pattern, wikitext, re.DOTALL | re.IGNORECASE)
    if not match:
        return None

    text = match.group(1)
    # Remove subsection headers
    text = re.sub(r"===+[^=]+=+", "", text)
    text = strip_wiki_markup(text)

    return text.strip() if text.strip() else None
