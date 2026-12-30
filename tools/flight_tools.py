import os
import sys

import requests
from dotenv import load_dotenv

load_dotenv()


def get_code(city: str):
    """Find airport codes of any city using SerpApi."""

    params = {
        "engine": "google_flights_autocomplete", 
        "q": city,
        "exclude_regions": "true", 
        "api_key": os.getenv("SERPAPI_KEY")
    }

    data = requests.get(
        "https://serpapi.com/search.json", 
        params=params, 
        timeout=60
    ).json()

    if "error" in data:
        print("Airport search error:", data["error"], file=sys.stderr)

    # Take the airports of the first suggestion that has any
    for place in data.get("suggestions", []):
        airports = place.get("airports", [])
        if airports:
            return ",".join(a["id"] for a in airports[:3])
    return None


def search_flights(source_city: str, destination_city: str, date: str):
    """Search one way flights between two cities. Give city names. Date format YYYY-MM-DD."""
    
    source_code = get_code(source_city)
    destination_code = get_code(destination_city)

    if not source_code or not destination_code:
        return "Error: no airport found. Try again with the nearest city that has an airport."

    params = {
        "engine": "google_flights", 
        "departure_id": source_code,
        "arrival_id": destination_code, 
        "outbound_date": date, 
        "type": "2",
        "currency": "INR", 
        "api_key": os.getenv("SERPAPI_KEY")
    }

    data = requests.get(
        "https://serpapi.com/search.json", 
        params=params, 
        timeout=60
    ).json()

    if "error" in data:
        return "Error: " + data["error"]

    flights = data.get("best_flights", []) + data.get("other_flights", [])
    if not flights:
        return "No flights found."

    result = f"Total flight options found: {len(flights)}\n"

    for number, item in enumerate(flights[:5], start=1):
        result += f"\nOption {number}: Rs {item.get('price')}, total {item.get('total_duration')} min\n"
        
        for flight in item["flights"]:   # each step of the journey
            start = flight["departure_airport"]
            end = flight["arrival_airport"]
            result += f"  {flight['airline']} {flight['flight_number']}\n"
            result += f"    Source: {start['name']} ({start['time']})\n"
            result += f"    Destination: {end['name']} ({end['time']})\n"

    link = data.get("search_metadata", {}).get("google_flights_url", "not available")
    return result + f"\nFlight booking link: {link}"

