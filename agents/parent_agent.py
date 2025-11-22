import re
from dataclasses import dataclass
from .utils import geocode_place, LocationInfo
from .weather_agent import WeatherAgent
from .places_agent import PlacesAgent
@dataclass
class ParsedIntent:
    place_query: str
    ask_weather: bool
    ask_places: bool

class TourismOrchestrator:
    def __init__(self):
        self.weather_agent = WeatherAgent()
        self.places_agent = PlacesAgent()
    def handle_user_query(self, message: str) -> str:
        message = message.strip()
        if not message:
            return "Please tell me where you want to go 😊"
        intent = self._parse_intent(message)
        if not intent.place_query:
            return (
                "I couldn't figure out which place you want to visit.\n\n"
                "Try something like: 'I'm going to go to Bangalore, "
                "what is the temperature there?'"
            )
        location = self._resolve_location(intent.place_query)
        if location is None:
            return (
                "I tried to look up that place but couldn't find it on the map.\n"
                "I'm not sure this place exists – maybe check the spelling?"
            )
        responses = []
        default_note = ""
        if not intent.ask_weather and not intent.ask_places:
            intent.ask_weather = True
            intent.ask_places = True
            default_note = (
                "Since you didn't specify, I gave you both the weather and places."
            )
        if intent.ask_weather:
            responses.append(self.weather_agent.get_weather_summary(location))
        if intent.ask_places:
            responses.append(self.places_agent.get_places_summary(location))
        if default_note:
            responses.append(default_note)
        return " ".join(responses)
    
    def _parse_intent(self, message: str) -> ParsedIntent:
        lowered = message.lower()
        weather_keywords = ["weather", "temperature", "hot", "cold", "rain"]
        ask_weather = any(word in lowered for word in weather_keywords)
        places_keywords = ["places", "visit", "attractions", "sightseeing"]
        ask_places = any(word in lowered for word in places_keywords)
        if ("plan" in lowered and "trip" in lowered) and not ask_places:
            ask_places = True
        place_query = self._extract_place(message)
        return ParsedIntent(
            place_query=place_query,
            ask_weather=ask_weather,
            ask_places=ask_places,
        )
    
    def _extract_place(self, text: str) -> str:
        match_to = re.search(r"\bto\s+([^,?.!]+)", text, flags=re.IGNORECASE)
        if match_to:
            candidate = match_to.group(1).strip()
            return candidate
        match_in = re.search(r"\bin\s+([^,?.!]+)", text, flags=re.IGNORECASE)
        if match_in:
            candidate = match_in.group(1).strip()
            return candidate
        words = text.strip()
        if words and len(words.split()) <= 4:
            return words
        return ""
    
    def _resolve_location(self, place_text: str) -> LocationInfo | None:
        return geocode_place(place_text)
