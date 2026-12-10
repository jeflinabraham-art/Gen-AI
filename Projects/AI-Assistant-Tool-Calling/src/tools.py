"""
Deterministic Python tools used by the AI personal assistant.

Important teaching point:
- The LLM decides WHICH tool to call and WHAT arguments to pass.
- These Python functions contain the real business logic and update local CSV files.

No external APIs. Everything is simulated with local files under data/.
"""

# csv is Python's built-in module for working with CSV files.
import csv

import json
import os
from datetime import datetime

import sys
from pathlib import Path

from langchain_core.tools import tool


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

DATA_DIR = PROJECT_ROOT / "data"
TODO_FILE = DATA_DIR / "todo.csv"
MEETINGS_FILE = DATA_DIR / "meetings.csv"
FLIGHTS_FILE = DATA_DIR / "flight_bookings.csv"
ORDERS_FILE = DATA_DIR / "orders.csv"

ALLOWED_TASK_STATUSES = {"pending", "in_progress", "completed"}

# In Python, a leading underscore conventionally indicates that a function is intended for internal use within the module.
def _next_id(prefix, number):
    """It generates unique-looking IDs by combining a prefix and a number."""
    return f"{prefix}-{number}"

def _count_data_rows(file_path):
    """Counts how many actual records exist in a CSV file, excluding the header."""
    if not os.path.exists(file_path):
        return 0

    with open(file_path, "r", encoding="utf-8") as file:

        # Python creates a CSV reader object (iterator) that reads CSV rows.
        # This object knows how to read the file, but it hasn't necessarily loaded all the rows into memory yet.
        reader = csv.reader(file)

        # Converts the CSV reader iterator into a normal Python list.
        # list(reader) loads the entire CSV into memory. This is perfectly fine for small CSV files. For very large CSV files, you should process rows directly using a for loop instead.
        rows = list(reader)

        # - Iterator: Reads data one row at a time when requested. Memory efficient.
        # - List: Stores all rows in memory, allowing indexing and repeated access.

    # First row is the header when the file is not empty.
    if len(rows) <= 1:
        return 0
    return len(rows) - 1


# Format	    Example
# %Y-%m-%d	    2026-12-08
# %Y/%m/%d	    2026/12/08
# %d-%m-%Y	    08-12-2026
# %B %d, %Y	    December 08, 2026
# %b %d, %Y	    Dec 08, 2026

# strptime = Parse
# strftime = Format.
def _format_display_date(date_text):
    """The purpose is to accept different date formats as string and convert them into one standard display format."""
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%d-%m-%Y", "%B %d, %Y", "%b %d, %Y"):
        try:
            # example date_text = "2026-12-08", This is just a normal Python string. Python doesn't automatically know that:
            # - 2026 is the year.
            # - 12 is the month.
            # - 08 is the day.
            # so, Parse using strptime(), Now Python understands the string as a proper date: datetime(2026, 12, 8).
            # strptime(): It converts a string into a Python datetime object.
            parsed = datetime.strptime(date_text.strip(), fmt)

            # strftime():  It converts a Python datetime object into a formatted string.
            return parsed.strftime("%B %d, %Y")


        except ValueError:
            continue
    return date_text



# Understanding the time formats
# Format	    Meaning	                       Example
# %H:%M	        24-hour time	               14:30
# %H:%M:%S	    24-hour time with seconds	   14:30:00
# %I:%M %p	    12-hour time	               02:30 PM
# %I %p	        Hour and AM/PM	               02 PM
# %I:%M%p	    No space before AM/PM	       2:30PM
# %I%p	        Hour without minutes	       02PM
def _format_display_time(time_text):
    """Its purpose is to standardize time values."""
    cleaned = time_text.strip()
    for fmt in ("%H:%M", "%H:%M:%S", "%I:%M %p", "%I %p", "%I:%M%p", "%I%p"):
        try:
            parsed = datetime.strptime(cleaned, fmt)

            # lstrip() removes specified characters from the beginning of a string.
            return parsed.strftime("%I:%M %p").lstrip("0")
        except ValueError:
            continue
    return time_text


# ---------------------------------------------------------------------------
# Tool 1 — Meeting Booking
# ---------------------------------------------------------------------------


@tool
def book_meeting(participants: list[str], date: str, time: str) -> str:
    """
    Book a meeting and save it to data/meetings.csv.

    Use this tool only when participants, date, and time are all known.
    If any required value is missing, ask the user first — do not guess.

    Args:
        participants: One or more people attending the meeting.
        date: Meeting date.
        time: Meeting time.

    Returns:
        str: Confirmation text or a clear validation error.
    """
    # Simple validation — return clear errors instead of inventing values.
    if not participants:
        return "Meeting could not be booked because the participant list is empty."

    # list comprehension: [new_value for item in iterable if condition]
    cleaned_participants = [p.strip() for p in participants if str(p).strip()]
    if not cleaned_participants:
        return "Meeting could not be booked because the participant list is empty."

    if not date or not str(date).strip():
        return "Meeting could not be booked because the date is missing."

    if not time or not str(time).strip():
        return "Meeting could not be booked because the time is missing."

    # generate IDs
    meeting_number = 1024 + _count_data_rows(MEETINGS_FILE)
    meeting_id = _next_id("MTG", meeting_number)

    participants_text = ", ".join(cleaned_participants)
    display_date = _format_display_date(str(date))
    display_time = _format_display_time(str(time))
    status = "CONFIRMED"

    # Append the booking to the local CSV file.
    file_exists = os.path.exists(MEETINGS_FILE)

    # Append mode ("a") automatically creates the file if it doesn't already exist.
    with open(MEETINGS_FILE, "a", encoding="utf-8") as file:
        writer = csv.writer(file)

        # 1. The file doesn't exist.
        # 2. The file exists but is empty.
        # If either is true, the CSV header is written.
        if not file_exists or os.path.getsize(MEETINGS_FILE) == 0:
            writer.writerow(["meeting_id", "participants", "date", "time", "status"])
        writer.writerow([meeting_id, participants_text, display_date, display_time, status])

    return (
        "Meeting booked successfully.\n\n"
        f"Meeting ID: {meeting_id}\n"
        f"Participants: {participants_text}\n"
        f"Date: {display_date}\n"
        f"Time: {display_time}\n"
        f"Status: {status}"
    )


# ---------------------------------------------------------------------------
# Tool 2 — Todo / Task Tracker
# ---------------------------------------------------------------------------


@tool
def add_task(task_name: str) -> str:
    """
    Add a new task to the local todo CSV file.

    Args:
        task_name (str): Name of the task to add.

    Returns:
        str: Confirmation message.
    """
    if not task_name or not str(task_name).strip():
        return "Task could not be added because the task name is empty."

    cleaned_name = str(task_name).strip()

    file_exists = os.path.exists(TODO_FILE)
    with open(TODO_FILE, "a", encoding="utf-8") as file:
        writer = csv.writer(file)
        if not file_exists or os.path.getsize(TODO_FILE) == 0:
            writer.writerow(["task_name", "status"])
        writer.writerow([cleaned_name, "pending"])

    return f'Task added successfully: "{cleaned_name}" (status: pending)'


@tool
def update_task_status(task_name: str, status: str) -> str:
    """
    Update the status of an existing task in data/todo.csv.

    Allowed statuses: pending, in_progress, completed.
    """
    if not task_name or not str(task_name).strip():
        return "Task could not be updated because the task name is empty."

    cleaned_status = str(status).strip().lower()
    if cleaned_status not in ALLOWED_TASK_STATUSES:
        return (
            f'Invalid status: {status}, Allowed status values are: pending, in_progress, completed.'
        )

    if not os.path.exists(TODO_FILE):
        return f'Task not found: "{task_name}"'

    with open(TODO_FILE, "r", encoding="utf-8") as file:

        # csv.DictReader() reads CSV data and converts each row into a Python dictionary (it returns an iterator).
        # DictReader() understands that:
        # - First row contains column names (headers).
        # - Remaining rows contain actual data.
        reader = csv.DictReader(file)

        # list(reader) → Converts the iterator into a list of dictionaries.
        rows = list(reader)

        fieldnames = reader.fieldnames or ["task_name", "status"]

    target = str(task_name).strip().lower()
    updated = False
    matched_name = None

    for row in rows:

        # row.get("task_name", "")
        # - If "task_name" exists, return its value.
        # - Otherwise, return an empty string.

        current_name = row.get("task_name", "").strip()
        if current_name.lower() == target:
            row["status"] = cleaned_status
            matched_name = current_name
            updated = True
            break

    if not updated:
        return f'Task not found: "{task_name}"'

    # "w" clears the existing file contents when opening it. That's why we first read all the rows into memory.
    with open(TODO_FILE, "w", encoding="utf-8") as file:
        # csv.DictWriter(): It takes Python dictionaries and writes them into CSV format.
        # Why do we need fieldnames?
        # Because Python needs to know:
        # - Which dictionary keys should become CSV columns.
        # - In what order those columns should appear.
        writer = csv.DictWriter(file, fieldnames=fieldnames)

        # This writes the column names into the first row of your CSV.
        writer.writeheader()

        # iterates through the list and writes each dictionary as a separate CSV row.
        writer.writerows(rows)

    return f'Task updated: "{matched_name}" -> {cleaned_status}'


@tool
def list_tasks(status: str = "") -> str:
    """
    List tasks from data/todo.csv.

    If status is provided, only tasks with that status are returned.
    If status is empty, all tasks are returned.
    """
    if not os.path.exists(TODO_FILE):
        return "No tasks found. Your todo list is empty."

    with open(TODO_FILE, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        rows = list(reader)

    if not rows:
        return "No tasks found. Your todo list is empty."

    cleaned_status = str(status).strip().lower() if status else ""
    if cleaned_status:
        if cleaned_status not in ALLOWED_TASK_STATUSES:
            return (
                f'Invalid status filter: {status}. Allowed values are: pending, in_progress, completed.'
            )
        rows = [row for row in rows if row.get("status", "").strip().lower() == cleaned_status]

    if not rows:
        if cleaned_status:
            return f'No tasks found with status "{cleaned_status}".'
        return "No tasks found. Your todo list is empty."

    lines = []
    for index, row in enumerate(rows, start=1):
        name = row.get("task_name", "").strip()
        task_status = row.get("status", "").strip()
        lines.append(f"{index}. {name} [{task_status}]")

    header = "Your tasks:" if not cleaned_status else f'Your "{cleaned_status}" tasks:'
    return header + "\n" + "\n".join(lines)


# ---------------------------------------------------------------------------
# Tool 3 — Flight Booking
# ---------------------------------------------------------------------------


@tool
def book_flight(destination: str, date: str, time: str) -> str:
    """
    Book a simulated flight and save it to data/flight_bookings.csv.

    Use this tool only when destination, date, and time are all known.
    If any required value is missing, ask the user first — do not guess.

    Args:
        destination (str): Travel destination city (for example: Delhi).
        date (str): Travel date (for example: 2026-09-15).
        time (str): Departure time (for example: 10:00 or 10 AM).

    """
    if not destination or not str(destination).strip():
        return "Flight could not be booked because the destination is empty."

    if not date or not str(date).strip():
        return "Flight could not be booked because the date is missing."

    if not time or not str(time).strip():
        return "Flight could not be booked because the time is missing."

    # Generate unique IDs
    booking_number = 1024 + _count_data_rows(FLIGHTS_FILE)
    booking_id = f"FLT-2026-{booking_number}"

    cleaned_destination = str(destination).strip()
    display_date = _format_display_date(str(date))
    display_time = _format_display_time(str(time))
    status = "CONFIRMED"

    file_exists = os.path.exists(FLIGHTS_FILE)
    with open(FLIGHTS_FILE, "a", encoding="utf-8") as file:
        writer = csv.writer(file)
        if not file_exists or os.path.getsize(FLIGHTS_FILE) == 0:
            writer.writerow(["booking_id", "destination", "date", "time", "status"])
        writer.writerow([booking_id, cleaned_destination, display_date, display_time, status])

    return (
        "Flight Booking Confirmed\n\n"
        f"Booking ID: {booking_id}\n"
        f"Destination: {cleaned_destination}\n"
        f"Date: {display_date}\n"
        f"Time: {display_time}\n"
        f"Status: {status}"
    )


# ---------------------------------------------------------------------------
# Tool 4 — Shopping / Order Placement
# ---------------------------------------------------------------------------


@tool
def place_order(items: list[dict]) -> str:
    """
    Place a simulated shopping order and save it to data/orders.csv.

    Each item must include:
        - name (str)
        - quantity (int greater than 0)
    """
    if not items:
        return "Order could not be placed because no items were provided."

    cleaned_items = []
    for item in items:
        if not isinstance(item, dict):
            return "Order could not be placed because an item is not a valid object."

        name = str(item.get("name", "")).strip()
        quantity = item.get("quantity", 0)

        if not name:
            return "Order could not be placed because an item is missing a name."

        try:
            quantity = int(quantity)
        except (TypeError, ValueError):
            return f'Order could not be placed because quantity for "{name}" is invalid.'

        if quantity <= 0:
            return f'Order could not be placed because quantity for "{name}" must be greater than zero.'

        cleaned_items.append({"name": name, "quantity": quantity})

    # Generate unique IDs
    order_number = 10482 + _count_data_rows(ORDERS_FILE)
    order_id = _next_id("ORD", order_number)

    status = "CONFIRMED"

    # Store items as a compact JSON string in the CSV for simplicity.
    # json.dumps(): Converts a Python object into a JSON string.
    items_json = json.dumps(cleaned_items)

    file_exists = os.path.exists(ORDERS_FILE)
    with open(ORDERS_FILE, "a", encoding="utf-8") as file:
        writer = csv.writer(file)
        if not file_exists or os.path.getsize(ORDERS_FILE) == 0:
            writer.writerow(["order_id", "items", "status"])
        writer.writerow([order_id, items_json, status])

    item_lines = []
    for item in cleaned_items:
        pretty_name = item["name"].title()
        item_lines.append(f"- {pretty_name} x {item['quantity']}")

    return (
        "Order Placed Successfully\n\n"
        f"Order ID: {order_id}\n\n"
        "Items:\n"
        + "\n".join(item_lines)
        + f"\n\nStatus: {status}"
    )


def get_all_tools():
    """
    Return the list of LangChain tools available to the assistant.

    Returns:
        list: All @tool-decorated functions used by the LLM.
    """
    return [
        book_meeting,
        add_task,
        update_task_status,
        list_tasks,
        book_flight,
        place_order,
    ]