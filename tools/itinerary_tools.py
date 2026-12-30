import os
from datetime import datetime, timedelta
from math import dist

import requests
from dotenv import load_dotenv

load_dotenv()


def position(place):
    """GPS location (latitude, longitude) of a place."""
    gps = place.get("gps_coordinates", {})
    return gps.get("latitude", 0), gps.get("longitude", 0)


def clean_address(address: str):
    """Remove Google Plus Code, like 'FQX8+9HJ, ', from an address."""
    words = [word for word in address.split() if "+" not in word]
    return " ".join(words) or "Address not found"


def create_itinerary(city: str, start_date: str, number_of_days: int):
    """Make a day wise sightseeing plan. start_date is the arrival date at the city (YYYY-MM-DD)."""

    # 1. Get tourist places from SerpApi (Google Maps)
    params = {
        "engine": "google_maps",
        "type": "search",
        "q": "tourist places in " + city,
        "api_key": os.getenv("SERPAPI_KEY")
    }
    try:
        data = requests.get("https://serpapi.com/search.json",
                            params=params, timeout=60).json()
    except (requests.RequestException, ValueError) as e:
        return f"Error: place search failed ({type(e).__name__})"

    if "error" in data:
        return "Error: " + data["error"]

    places = data.get("local_results", [])[:8]
    if not places:
        return "No places found."

    # 2. Make the plan day by day
    start = datetime.strptime(start_date, "%Y-%m-%d")
    result = f"DAY WISE PLAN - {city}\n"

    for day in range(1, number_of_days + 1):
        current_date = start + timedelta(days=day - 1)
        first_day = day == 1
        last_day = day == number_of_days

        # Fewer places on the arrival and return days
        count = 1 if (first_day or last_day) and number_of_days > 1 else 2

        # 3. Use GPS to keep nearby places on the same day
        today = []
        while places and len(today) < count:
            if not today:
                today.append(places.pop(0))
            else:
                nearest = min(places, key=lambda p: dist(position(p), position(today[0])))
                places.remove(nearest)
                today.append(nearest)

        # 4. Write the day
        result += f"\nDay {day} ({current_date:%d %b %Y, %A})\n"
        if first_day:
            result += "- Arrive and check in at the hotel\n"
        for place in today:
            result += f"- Visit {place['title']} (rating {place.get('rating', 'not found')})\n"
            result += f"    {clean_address(place.get('address', ''))}\n"
        if not today:
            result += "- Free time, local market and food\n"
        if last_day:
            result += "- Check out and start the return journey\n"

    return result


if __name__ == "__main__":
    print(create_itinerary("Goa", "2027-01-18", 5))