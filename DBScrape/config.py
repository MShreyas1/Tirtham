WIKI_API = "https://en.wikipedia.org/w/api.php"
USER_AGENT = "TirthamTempleBot/1.0 (temple research project)"
REQUEST_DELAY = 1.0  # seconds between API calls (Wikipedia asks for 1 req/sec)
BATCH_SIZE = 50  # max categorymembers per API request

# Top-level category to walk for state subcategories
ROOT_CATEGORY = "Category:Hindu_temples_in_India_by_state_or_union_territory"

# Direct state categories (fallback / supplement)
STATE_CATEGORIES = [
    "Category:Hindu_temples_in_Andhra_Pradesh",
    "Category:Hindu_temples_in_Arunachal_Pradesh",
    "Category:Hindu_temples_in_Assam",
    "Category:Hindu_temples_in_Bihar",
    "Category:Hindu_temples_in_Chhattisgarh",
    "Category:Hindu_temples_in_Delhi",
    "Category:Hindu_temples_in_Goa",
    "Category:Hindu_temples_in_Gujarat",
    "Category:Hindu_temples_in_Haryana",
    "Category:Hindu_temples_in_Himachal_Pradesh",
    "Category:Hindu_temples_in_Jammu_and_Kashmir",
    "Category:Hindu_temples_in_Jharkhand",
    "Category:Hindu_temples_in_Karnataka",
    "Category:Hindu_temples_in_Kerala",
    "Category:Hindu_temples_in_Madhya_Pradesh",
    "Category:Hindu_temples_in_Maharashtra",
    "Category:Hindu_temples_in_Manipur",
    "Category:Hindu_temples_in_Meghalaya",
    "Category:Hindu_temples_in_Mizoram",
    "Category:Hindu_temples_in_Nagaland",
    "Category:Hindu_temples_in_Odisha",
    "Category:Hindu_temples_in_Puducherry",
    "Category:Hindu_temples_in_Punjab,_India",
    "Category:Hindu_temples_in_Rajasthan",
    "Category:Hindu_temples_in_Sikkim",
    "Category:Hindu_temples_in_Tamil_Nadu",
    "Category:Hindu_temples_in_Telangana",
    "Category:Hindu_temples_in_Tripura",
    "Category:Hindu_temples_in_Uttar_Pradesh",
    "Category:Hindu_temples_in_Uttarakhand",
    "Category:Hindu_temples_in_West_Bengal",
]

DATA_DIR = "data"
PROFILES_DIR = "data/profiles"
INDEX_FILE = "data/temples_index.json"
