import sys
from pathlib import Path

# So that the "tools" folder can be imported
sys.path.append(str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from tools import (budget_tools, bus_tools, destination_tools, flight_tools,
                   hotel_tools, itinerary_tools, train_tools)

load_dotenv(override=True)

mcp = FastMCP("travel-planner")


@mcp.tool()
def get_places(city: str) -> str:
    """Tourist places of a city with ratings."""
    return destination_tools.get_places(city)


@mcp.tool()
def search_flights(source_city: str, destination_city: str, date: str) -> str:
    """Search one way flights. Give city names. Date format YYYY-MM-DD."""
    return flight_tools.search_flights(source_city, destination_city, date)


@mcp.tool()
def search_trains(source: str, destination: str, date: str, return_date: str = "") -> str:
    """Search trains. Give return_date for return trains too. Date format YYYY-MM-DD."""
    return train_tools.search_trains(source, destination, date, return_date)


@mcp.tool()
def search_world_trains(source: str, destination: str, date: str) -> str:
    """One way trains outside India or across a border. Date format YYYY-MM-DD."""
    return train_tools.search_world_trains(source, destination, date)


@mcp.tool()
def search_buses(source: str, destination: str, date: str) -> str:
    """Search buses between two cities. Date format YYYY-MM-DD."""
    return bus_tools.search_buses(source, destination, date)


@mcp.tool()
def search_hotels(city: str, check_in: str, check_out: str, level: str = "medium") -> str:
    """Search hotel prices. Date format YYYY-MM-DD. level: low, medium or high."""
    return hotel_tools.search_hotels(city, check_in, check_out, level)


@mcp.tool()
def calculate_budget(ticket_price: int, hotel_price: int, nights: int, people: int,
                     food_per_day: int, persons_per_room: int,
                     local_per_day: int, sightseeing_per_person: int,
                     user_budget: int = 0, contingency_percent: int = 0) -> str:
    """Trip cost in INR. ticket_price is one way per person, hotel_price is per room
    per night. food_per_day and local_per_day are per person per day.
    sightseeing_per_person is for the whole trip. user_budget = 0 if not given.
    contingency_percent is extra money for sudden costs (default 0)."""
    return budget_tools.calculate_budget(ticket_price, hotel_price, nights, people,
                                         food_per_day, persons_per_room,
                                         local_per_day, sightseeing_per_person,
                                         user_budget, contingency_percent)


@mcp.tool()
def create_itinerary(city: str, start_date: str, number_of_days: int) -> str:
    """Day wise sightseeing plan. start_date is the arrival date (YYYY-MM-DD)."""
    return itinerary_tools.create_itinerary(city, start_date, number_of_days)


if __name__ == "__main__":
    mcp.run()