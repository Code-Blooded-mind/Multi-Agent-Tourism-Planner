from typing import Optional
from .utils import LocationInfo, call_open_meteo

class WeatherAgent:
    def get_weather_summary(self, location: LocationInfo) -> str:
        raw = call_open_meteo(location.latitude, location.longitude)
        if not raw:
            return (
                f"I couldn't fetch the weather for {location.display_name} "
                "right now."
            )
        current = raw.get("current", {})
        temperature = current.get("temperature_2m")
        hourly_prob = None
        try:
            probs = raw.get("hourly", {}).get("precipitation_probability", [])
            if probs:
                hourly_prob = probs[0]
        except Exception:
            hourly_prob = None
        if temperature is None:
            return (
                f"I found your location ({location.display_name}), "
                "but I couldn't read the temperature from the API response."
            )
        temp_part = f"In {location.name} it's currently {temperature:.1f}°C"
        if hourly_prob is not None:
            return f"{temp_part} with about {hourly_prob:.0f}% chance of rain soon."
        else:
            return f"{temp_part}."
