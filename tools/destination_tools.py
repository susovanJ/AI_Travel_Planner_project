import os
import requests
from dotenv import load_dotenv

load_dotenv()

def find_places(city: str):
    """Return the list of places and the error message, if any."""
    
    params = {
        "engine": "google_maps", 
        "type": "search", 
        "q": "tourist places in " + city,
        "api_key": os.getenv("SERPAPI_KEY")
    }

    data = requests.get(
        "https://serpapi.com/search.json", 
        params=params, timeout=60
    ).json()

    return data.get("local_results", [])[:8], data.get("error")

def get_places(city: str):
    """Get tourist places of a city with ratings."""
    places, error = find_places(city)
    if error:
        return "Error: " + error

    result = ""
    for place in places:
        result += f"{place['title']}, rating {place.get('rating')}, {place.get('address')}\n"
    return result or "No places found."

