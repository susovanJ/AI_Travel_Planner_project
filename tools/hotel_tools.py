import os
import requests
from urllib.parse import quote_plus
from dotenv import load_dotenv

load_dotenv()



def search_hotels(city: str, check_in: str, check_out: str, level: str = "medium"):
    """Search hotel prices. Date format YYYY-MM-DD. level: low, medium or high."""
    params = {
        "engine": "google_hotels", 
        "q": "hotels in " + city, 
        "check_in_date": check_in,
        "check_out_date": check_out, 
        "currency": "INR", 
        "api_key": os.getenv("SERPAPI_KEY")
    }

    if level == "low":
        params["sort_by"] = "3"            # lowest price first
    elif level == "medium":
        params["hotel_class"] = "3"        # 3 star hotels
    elif level == "high":
        params["hotel_class"] = "4,5"      # 4 and 5 star hotels

    data = requests.get(
        "https://serpapi.com/search.json", 
        params=params, 
        timeout=60
    ).json()
    
    if "error" in data:
        return "Error: " + data["error"]

    result = ""
    for hotel in data.get("properties", [])[:5]:
        price = hotel.get("rate_per_night", {}).get("lowest")
        result += f"{hotel['name']}, price {price}, rating {hotel.get('overall_rating')}\n"

        # if SerpApi gives no link, make a Google Hotels search link
        link = hotel.get("link")
        if not link:
            link = "https://www.google.com/travel/search?q=" + quote_plus(hotel["name"] + " " + city)
        result += f"  Link: {link}\n"
    return result or "No hotels found."