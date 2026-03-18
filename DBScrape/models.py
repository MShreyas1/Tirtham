from dataclasses import dataclass, field, asdict
from typing import Optional
import json


@dataclass
class TempleProfile:
    name: str
    wikipedia_title: str
    wikipedia_url: str
    main_deity: Optional[str] = None
    location_state: Optional[str] = None
    location_city: Optional[str] = None
    location_district: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    description: Optional[str] = None
    history: Optional[str] = None
    architectural_style: Optional[str] = None
    year_built: Optional[str] = None
    significance: Optional[str] = None
    festivals: list[str] = field(default_factory=list)
    image_urls: list[str] = field(default_factory=list)
    website: Optional[str] = None
    tradition: Optional[str] = None
    governing_body: Optional[str] = None
    raw_infobox: dict = field(default_factory=dict)

    def to_dict(self):
        return asdict(self)

    def to_json(self):
        return json.dumps(self.to_dict(), indent=2, ensure_ascii=False)
