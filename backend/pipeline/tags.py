"""Rule-based, deterministic tag generation for temple records."""

from __future__ import annotations

MAX_TAGS = 8

# Architectural style patterns
ARCH_TAGS = {
    "Dravidian": ["dravidian", "gopuram", "vimana", "tamil", "kerala"],
    "Nagara": ["nagara", "shikhara", "north indian"],
    "Vesara": ["vesara", "hoysala", "chalukya", "deccan"],
    "Cave Temple": ["cave", "rock-cut", "rock cut", "excavated"],
}

# Deity → tradition mapping
DEITY_TRADITION = {
    "Shaiva": ["shiva", "shankar", "mahadev", "lingam", "jyotirlinga", "nataraja", "rudra"],
    "Vaishnava": [
        "vishnu", "venkateswara", "krishna", "rama", "narayana", "jagannath",
        "balaji", "ranganatha", "trivikrama",
    ],
    "Shakti": [
        "devi", "durga", "kali", "parvati", "lakshmi", "saraswati", "meenakshi",
        "chamundeshwari", "ambika", "shakti peetha", "shakti",
    ],
    "Ganesha": ["ganesha", "ganesh", "vinayaka", "ganapati"],
    "Murugan": ["murugan", "kartikeya", "subramanya"],
}

# Special significance keywords
SIGNIFICANCE_TAGS = {
    "Jyotirlinga": ["jyotirlinga"],
    "Char Dham": ["char dham", "chardham"],
    "UNESCO": ["unesco", "world heritage"],
    "108 Divya Desam": ["divya desam", "divya prabandham"],
    "51 Shakti Peetha": ["shakti peetha"],
    "Ancient": [],  # handled by year logic
    "Hill Temple": ["hill", "hilltop", "tirumala", "chamundi hill"],
    "Coastal": ["coastal", "beach", "sea", "ocean", "shore", "seashore"],
}


def _lower(*texts: str | None) -> str:
    """Concatenate and lower-case all non-None text fields."""
    return " ".join(t.lower() for t in texts if t)


def generate_tags(
    *,
    name: str | None,
    deity: str | None,
    description: str | None,
    significance: str | None,
    architectural_style: str | None,
    year_built: str | None,
    tradition: str | None,
    state: str | None,
    city: str | None,
) -> list[str]:
    tags: list[str] = []
    corpus = _lower(name, deity, description, significance, architectural_style, tradition)

    # --- Architectural style ---
    arch = _lower(architectural_style)
    for tag, keywords in ARCH_TAGS.items():
        if any(k in arch or k in corpus for k in keywords):
            tags.append(tag)
            break  # one arch tag is enough

    # --- Tradition (from deity or tradition field) ---
    deity_corpus = _lower(deity, tradition)
    for tag, keywords in DEITY_TRADITION.items():
        if any(k in deity_corpus for k in keywords):
            tags.append(tag)
            break

    # --- Special significance ---
    for tag, keywords in SIGNIFICANCE_TAGS.items():
        if not keywords:
            continue
        if any(k in corpus for k in keywords):
            tags.append(tag)

    # --- Age from year_built ---
    if year_built:
        year_str = year_built.lower()
        # Try to extract a 4-digit year
        import re
        m = re.search(r"\b(\d{3,4})\b", year_str)
        if m:
            yr = int(m.group(1))
            if "bc" in year_str or "bce" in year_str:
                tags.append("Ancient")
            elif yr < 1000:
                tags.append("Ancient")
            elif yr < 1700:
                tags.append("Medieval")
            else:
                tags.append("Modern")
        elif any(w in year_str for w in ["ancient", "prehistoric", "vedic"]):
            tags.append("Ancient")
        elif any(w in year_str for w in ["century"]):
            # e.g. "6th century" or "12th century"
            m2 = re.search(r"(\d+)", year_str)
            if m2:
                cent = int(m2.group(1))
                if cent <= 10:
                    tags.append("Ancient")
                elif cent <= 17:
                    tags.append("Medieval")
                else:
                    tags.append("Modern")

    # --- Geography ---
    if "hill" in corpus or "tirumala" in corpus:
        if "Hill Temple" not in tags:
            tags.append("Hill Temple")
    if any(k in corpus for k in ["coastal", "beach", "sea shore", "ocean"]):
        if "Coastal" not in tags:
            tags.append("Coastal")

    # --- State tag ---
    if state and state not in tags:
        tags.append(state)

    # De-duplicate while preserving order, cap at MAX_TAGS
    seen: set[str] = set()
    result: list[str] = []
    for t in tags:
        if t not in seen:
            seen.add(t)
            result.append(t)
        if len(result) == MAX_TAGS:
            break

    return result
