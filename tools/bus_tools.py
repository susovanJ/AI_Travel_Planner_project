from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

def search_buses(source: str, destination: str, date: str):
    """Search buses between two cities on the web. Date format YYYY-MM-DD."""
    response = OpenAI().responses.create(
        model="gpt-4.1-mini",
        tools=[{"type": "web_search"}],
        input=(
            f"Buses from {source} to {destination} on {date}. Say how many options you found. "
            "For each show bus operator, boarding point and time, getting down point and time, and fare. "
            "Only list buses that you actually see on a web page for this route. "
            "Never invent an operator, time or fare. "
            "Never give only a summary or a fare range; list up to 3 buses one by one. "
            "If there is a change, show every bus in the journey. "
            "If there is no direct bus, search for connecting buses through big cities "
            "and name the bus stand for boarding, changing and getting down. "
            "If there is no such bus, answer only 'No bus found'. "
            "Write 'not found' for unknown details. Answer in English. "
            "Do not add notes, advice, videos or source links."
        ),
    )
    if "no bus found" in response.output_text.lower():
        return "No bus found."
    return response.output_text + "\nBus booking link: https://www.redbus.in"