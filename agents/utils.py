from dataclasses import dataclass
from typing import Optional, List
import requests

OSM_USER_AGENT = (
    "multi-agent-tourism-demo/1.4 (contact: your-email@example.com)"
)

@dataclass
class LocationInfo:
    name: str
    latitude: float
    longitude: float
    display_name: str
    country: Optional[str] = None

class HTTPClient:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": OSM_USER_AGENT})
    def get(self, url: str, **kwargs) -> requests.Response:
        resp = self.session.get(url, timeout=20, **kwargs)
        resp.raise_for_status()
        return resp
    def post(self, url: str, **kwargs) -> requests.Response:
        resp = self.session.post(url, timeout=25, **kwargs)
        resp.raise_for_status()
        return resp
    
http_client = HTTPClient()

def _geocode_with_nominatim(place_text: str) -> Optional[LocationInfo]:
    url = "https://nominatim.openstreetmap.org/search"
    params = {
        "q": place_text,
        "format": "json",
        "limit": 1,
        "addressdetails": 1,
    }
    try:
        resp = http_client.get(url, params=params)
    except Exception:
        return None
    data = resp.json()
    if not data:
        return None
    first = data[0]
    address = first.get("address", {})
    country = address.get("country")
    return LocationInfo(
        name=place_text.strip(),
        latitude=float(first["lat"]),
        longitude=float(first["lon"]),
        display_name=first.get("display_name", place_text),
        country=country,
    )

def _geocode_with_photon(place_text: str) -> Optional[LocationInfo]:
    url = "https://photon.komoot.io/api/"
    params = {
        "q": place_text,
        "limit": 1,
    }
    try:
        resp = http_client.get(url, params=params)
    except Exception:
        return None
    data = resp.json()
    features = data.get("features") or []
    if not features:
        return None
    first = features[0]
    geometry = first.get("geometry") or {}
    coords = geometry.get("coordinates") or []
    if len(coords) != 2:
        return None
    lon, lat = coords
    props = first.get("properties") or {}
    display_name_parts = [
        part
        for part in [
            props.get("name"),
            props.get("city"),
            props.get("state"),
            props.get("country"),
        ]
        if part
    ]
    display_name = ", ".join(display_name_parts) or place_text
    country = props.get("country")
    return LocationInfo(
        name=place_text.strip(),
        latitude=float(lat),
        longitude=float(lon),
        display_name=display_name,
        country=country,
    )

def geocode_place(place_text: str) -> Optional[LocationInfo]:
    place_text = (place_text or "").strip()
    if not place_text:
        return None
    loc = _geocode_with_nominatim(place_text)
    if loc is not None:
        return loc
    return _geocode_with_photon(place_text)

def call_open_meteo(latitude: float, longitude: float) -> Optional[dict]:
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,precipitation",
        "hourly": "precipitation_probability",
        "forecast_days": 1,
        "timezone": "auto",
    }
    try:
        resp = http_client.get(url, params=params)
    except Exception:
        return None
    data = resp.json()
    return data

def call_overpass_for_attractions(
    latitude: float,
    longitude: float,
    radius_m: int = 50000,
    max_results: int = 10,
) -> List[str]:
    query = f"""
    [out:json][timeout:30];
    (
      node["tourism"="attraction"](around:{radius_m},{latitude},{longitude});
      way["tourism"="attraction"](around:{radius_m},{latitude},{longitude});
      node["leisure"="park"](around:{radius_m},{latitude},{longitude});
      way["leisure"="park"](around:{radius_m},{latitude},{longitude});
    );
    out tags {max_results};
    """
    url = "https://overpass-api.de/api/interpreter"
    try:
        resp = http_client.post(url, data=query.encode("utf-8"))
    except Exception:
        return []
    data = resp.json()
    elements = data.get("elements", [])
    names: List[str] = []
    for el in elements:
        tags = el.get("tags", {})
        name = tags.get("name")
        if name and name not in names:
            names.append(name)
        if len(names) >= max_results:
            break
    return names

def call_wikipedia_geosearch(
    latitude: float,
    longitude: float,
    radius_m: int = 50000,
    max_results: int = 10,
) -> List[str]:
    url = "https://en.wikipedia.org/w/api.php"
    radius = min(radius_m, 10000) 
    params = {
        "action": "query",
        "list": "geosearch",
        "gscoord": f"{latitude}|{longitude}",
        "gsradius": radius,
        "gslimit": max_results,
        "format": "json",
    }
    try:
        resp = http_client.get(url, params=params)
    except Exception:
        return []
    data = resp.json()
    results = data.get("query", {}).get("geosearch", []) or []
    names: List[str] = []
    for item in results:
        title = item.get("title")
        if title and title not in names:
            names.append(title)
        if len(names) >= max_results:
            break
    return names

def call_wikipedia_country_attractions(
    country_name: str,
    max_results: int = 10,
) -> List[str]:
    if not country_name:
        return []
    url = "https://en.wikipedia.org/w/api.php"
    params = {
        "action": "query",
        "list": "search",
        "srsearch": f"tourist attractions in {country_name}",
        "srlimit": max_results,
        "format": "json",
    }
    try:
        resp = http_client.get(url, params=params)
    except Exception:
        return []
    data = resp.json()
    results = data.get("query", {}).get("search", []) or []
    names: List[str] = []
    for item in results:
        title = item.get("title")
        if title and title not in names:
            names.append(title)
        if len(names) >= max_results:
            break
    return names

def get_tourist_attractions(
    latitude: float,
    longitude: float,
    radius_m: int = 50000,
    max_results: int = 10,
    country_name: Optional[str] = None,
) -> List[str]:
    names = call_overpass_for_attractions(
        latitude=latitude,
        longitude=longitude,
        radius_m=radius_m,
        max_results=max_results,
    )
    if names:
        return names
    names = call_wikipedia_geosearch(
        latitude=latitude,
        longitude=longitude,
        radius_m=radius_m,
        max_results=max_results,
    )
    if names:
        return names
    if country_name:
        names = call_wikipedia_country_attractions(
            country_name=country_name,
            max_results=max_results,
        )
    return names or []
