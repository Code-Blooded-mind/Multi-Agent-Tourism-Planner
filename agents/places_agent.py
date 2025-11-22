from typing import List
from .utils import LocationInfo, get_tourist_attractions

class PlacesAgent:
    def get_places(self, location: LocationInfo, max_results: int = 5) -> List[str]:
        return get_tourist_attractions(
            latitude=location.latitude,
            longitude=location.longitude,
            radius_m=50000,
            max_results=max_results,
            country_name=location.country,
        )
    
    def get_places_summary(self, location: LocationInfo) -> str:
        places = self.get_places(location)
        if not places:
            return (
                f"I couldn't find tourist attractions near "
                f"{location.display_name} using open data sources."
            )
        bullet_list = "\n- " + "\n- ".join(places)
        return f"In {location.name} these are some places you can visit:{bullet_list}"
