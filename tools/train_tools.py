import os
import sys
import time
from datetime import datetime, timedelta

import requests
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()   # read RAILCORE_KEY from the .env file


# Ask RailCore a question and get the answer
def call_api(path, params=None):
    url = "https://ir.railcore.tech/v1" + path
    headers = {"X-RailCore-Key": os.getenv("RAILCORE_KEY")}

    try:
        response = requests.get(url, params=params, headers=headers, timeout=30)

        # 429 means too many requests: wait a little and try once more
        if response.status_code == 429:
            wait = int(response.headers.get("Retry-After", 10))
            if wait <= 60:
                time.sleep(wait)
                response = requests.get(url, params=params, headers=headers, timeout=30)

        return response.json()
    except Exception as e:
        return {"success": False, "error": {"code": str(e)}}


# Find station codes using RailCore station search
def find_codes(place):
    place = place.strip()
    if place.isupper() and len(place) <= 4:
        return [place]   # user typed a station code

    # ask OpenAI for the station codes, so that any place works
    try:
        answer = OpenAI().responses.create(
            model="gpt-4.1-mini",
            input=(
                f"Indian Railways station codes for {place}. Give up to 4 main stations. "
                "If the place has no station, give the nearest big station. "
                "Answer only the codes separated by commas."
            ),
        ).output_text
        codes = [c.strip().upper() for c in answer.split(",")
                 if c.strip().isalpha() and len(c.strip()) <= 5]
        if codes:
            return codes[:4]
    except Exception as e:
        print("Station code error:", type(e).__name__, file=sys.stderr)

    body = call_api("/stations/search", {"q": place, "limit": 3})
    if not body["success"]:
        print("Station search error:", body["error"], file=sys.stderr)
        return []

    stations = body["data"]
    if isinstance(stations, dict):   # list may be inside "stations" or "results"
        stations = stations.get("stations") or stations.get("results") or []

    codes = []
    for station in stations:
        code = station.get("station_code") or station.get("code")
        if code:
            codes.append(code)

    if not codes:
        print("Station search answer:", body["data"], file=sys.stderr)
    return codes


# Get the fare of a train
def get_fare(train, from_code, to_code):
    if train["classes"] == ["GS"]:
        return "General ticket only"

    body = call_api("/fares/estimate", {
        "train_number": train["train_number"],
        "from": from_code,
        "to": to_code,
        "quota": "GN",
    })

    if body["success"]:
        fares = body["data"]["fares"]
    else:
        # use the fare that came with the train search, if there is one
        fares = train.get("availability_summary") or []

    text = []
    for item in fares:
        if item.get("fare"):
            text.append(f"{item['class_code']} Rs {item['fare']}")

    if text:
        return ", ".join(text)
    if body["success"] or body["error"]["code"] == "NOT_FOUND":
        return "not found"
    return "Error: " + body["error"]["code"]


# Find trains in one direction on one date
def one_way(from_codes, to_codes, date):
    trains = {}   # train number -> train details (no repeats)
    error = ""

    for from_code in from_codes:
        for to_code in to_codes:
            body = call_api("/routes/trains", {
                "from": from_code,
                "to": to_code,
                "date": date,
                "match": "station",   # only these two stations
            })

            if body["success"]:
                for train in body["data"]["trains"]:
                    trains[train["train_number"]] = train
            else:
                error = body["error"]["code"]

    if not trains:
        return f"No train found. From {from_codes} To {to_codes}. {error}\n"

    result = f"Total options found: {len(trains)}\n"
    number = 1

    for train in list(trains.values())[:3]:   # only 3, so it is faster
        src = train["from_station_code"]
        dst = train["to_station_code"]

        start = datetime.strptime(date + " " + train["departure_time"], "%Y-%m-%d %H:%M")
        end = start + timedelta(minutes=train["duration_minutes"])

        result += f"\n{number}. {train['train_name']} (Train No. {train['train_number']})\n"
        result += f"- Source: {train['from_station_name']} ({src}), {start:%d %b %Y, %H:%M}\n"
        result += f"- Destination: {train['to_station_name']} ({dst}), {end:%d %b %Y, %H:%M}\n"
        result += f"- Fare: {get_fare(train, src, dst)}\n"
        result += f"- Running days: {', '.join(train['running_days'])}\n"
        result += "- Train booking link: https://www.irctc.co.in\n"
        number += 1

    return result


# Change 2027-1-7 to 2027-01-07
def fix_date(date):
    return datetime.strptime(date.strip(), "%Y-%m-%d").strftime("%Y-%m-%d")


# Main function: going trains, and return trains if a return date is given
def search_trains(source: str, destination: str, date: str, return_date: str = ""):
    """Search trains between two places. Date format YYYY-MM-DD."""
    try:
        date = fix_date(date)
        if return_date.strip():
            return_date = fix_date(return_date)
    except ValueError:
        return "Wrong date. Write it like 2027-01-07."

    from_codes = find_codes(source)
    to_codes = find_codes(destination)

    result = f"GOING: {source} to {destination}\n"
    going = one_way(from_codes, to_codes, date)
    # no direct train: search the web, which can also show where to change
    if "Total options found" not in going:
        going += "From web search (please check on IRCTC):\n"
        going += search_world_trains(source, destination, date) + "\n"
    result += going

    if return_date.strip():
        result += f"\nRETURN: {destination} to {source}\n"
        back = one_way(to_codes, from_codes, return_date)
        if "Total options found" not in back:
            back += "From web search (please check on IRCTC):\n"
            back += search_world_trains(destination, source, return_date) + "\n"
        result += back

    return result

# Trains outside India: RailCore has no data, so search the web
def search_world_trains(source: str, destination: str, date: str):
    """Search trains outside India on the web. Date format YYYY-MM-DD."""
    try:
        response = OpenAI().responses.create(
            model="gpt-4.1-mini",
            tools=[{"type": "web_search"}],
            input=(
                f"Trains from {source} to {destination} on {date}. "
                "If you cannot go by train, answer only 'No train found'. "
                "Otherwise show each option: train name, departure station and time, "
                "arrival station and time, fare per person in Indian rupees, and the "
                "official booking website. If there is no direct train, show where to change. "
                "Write 'not found' for unknown details. Never guess. Answer in English."
            ),
        )
    except Exception as e:
        return f"Error: train search failed ({type(e).__name__})"

    return response.output_text