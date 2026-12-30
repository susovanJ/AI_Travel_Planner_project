def calculate_budget(ticket_price: int, hotel_price: int, nights: int, people: int,
                     food_per_day: int, persons_per_room: int,
                     local_per_day: int, sightseeing_per_person: int,
                     user_budget: int = 0, contingency_percent: int = 0):
    """Calculate trip cost in INR."""
    if people < 1 or persons_per_room < 1:
        return "Error: people and persons_per_room must be at least 1."

    days = nights + 1
    rooms = (people + persons_per_room - 1) // persons_per_room   # round up

    travel = ticket_price * 2 * people            # going and return
    hotel = hotel_price * nights * rooms
    food = food_per_day * days * people
    local = local_per_day * days * people
    sightseeing = sightseeing_per_person * people
    contingency = (travel + hotel + food) * contingency_percent // 100   # extra money
    total = travel + hotel + food + local + sightseeing + contingency

    result = f"- Transport Cost: Rs {travel}\n"
    result += f"- Hotel Cost: Rs {hotel} ({nights} nights, {rooms} room(s))\n"
    result += f"- Food Cost: Rs {food}\n"
    result += f"- Local Transportation: Rs {local}\n"
    result += f"- Sightseeing: Rs {sightseeing}\n"
    result += f"- Contingency: Rs {contingency}\n"
    result += f"Total Estimated Cost: Rs {total}\n"
    result += f"Estimated Cost per Person: Rs {total // people}\n"

    if user_budget == 0:
        result += "No budget given."
    elif total > user_budget:
        result += f"User's Budget: Rs {user_budget}\nAdditional Amount Required: Rs {total - user_budget}"
    else:
        result += f"User's Budget: Rs {user_budget}\nAmount Saved: Rs {user_budget - total}"
    return result