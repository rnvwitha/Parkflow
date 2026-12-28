"""Vehicle registration, parking spaces and CSV storage for PARKFLOW."""

import csv
from pathlib import Path

from billing import RATES, calculate_bill, timestamp

DATA_DIR = Path(__file__).resolve().parent / "data"
CAPACITY = {"Car": 10, "Bike": 10}
ACTIVE_FIELDS = ("ticket", "vehicle", "category", "slot", "entry_time", "hourly_rate")
HISTORY_FIELDS = ACTIVE_FIELDS + ("exit_time", "duration_seconds", "hours_billed", "fee")
SLOT_FIELDS = ("slot", "category", "status", "vehicle")


def write_csv(filename, fields, rows):
    # Finish writing a temporary file before replacing the previous copy.
    path = DATA_DIR / filename
    temporary = path.with_suffix(".tmp")
    with temporary.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)


def read_csv(filename, fields):
    with (DATA_DIR / filename).open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file, strict=True)
        if reader.fieldnames != list(fields):
            raise ValueError(f"Unexpected headings in {filename}. Check the CSV file.")
        rows = []
        for row in reader:
            if None in row or not all(row.values()):
                raise ValueError(f"Incomplete record in {filename}, line {reader.line_num}.")
            # CSV values arrive as strings. Convert numbers before doing arithmetic.
            for field in ("hourly_rate", "duration_seconds", "hours_billed", "fee"):
                if field in row:
                    row[field] = int(row[field])
            rows.append(row)
        return rows


def slot_status(active):
    """Build the list of all parking spaces from the current tickets."""
    occupied = {record["slot"]: record["vehicle"] for record in active}
    slots = []
    for category, count in CAPACITY.items():
        for number in range(1, count + 1):
            slot = category[0] + str(number).zfill(2)
            vehicle = occupied.get(slot, "")
            status = "Occupied" if vehicle else "Free"
            slots.append({"slot": slot, "category": category,
                          "status": status, "vehicle": vehicle})
    return slots


def update_slots(active):
    # slots.csv is a display copy. The active tickets determine availability.
    try:
        write_csv("slots.csv", SLOT_FIELDS, slot_status(active))
    except OSError as error:
        print("Could not refresh slots.csv. Close it and restart PARKFLOW.")
        print(error)


def load_records():
    DATA_DIR.mkdir(exist_ok=True)
    if not any(DATA_DIR.glob("*.csv")):
        write_csv("active_vehicles.csv", ACTIVE_FIELDS, [])
        write_csv("history.csv", HISTORY_FIELDS, [])

    active = read_csv("active_vehicles.csv", ACTIVE_FIELDS)
    history = read_csv("history.csv", HISTORY_FIELDS)

    # If the program stopped just after saving a bill, finish that exit.
    completed = {row["ticket"]: row for row in history}
    if len(completed) != len(history):
        raise ValueError("Duplicate ticket in history.csv.")
    remaining = []
    for row in active:
        old = completed.get(row["ticket"])
        if old is None:
            remaining.append(row)
        elif any(old[key] != row[key] for key in ACTIVE_FIELDS):
            raise ValueError("A ticket has conflicting records. Check the CSV files.")
    if len(remaining) != len(active):
        active = remaining
        write_csv("active_vehicles.csv", ACTIVE_FIELDS, active)

    for field in ("ticket", "vehicle", "slot"):
        if len({row[field] for row in active}) != len(active):
            raise ValueError(f"Duplicate {field} in active_vehicles.csv.")
    valid_slots = {row["slot"]: row["category"] for row in slot_status([])}
    for row in active:
        if valid_slots.get(row["slot"]) != row["category"]:
            raise ValueError("Invalid slot or category in active_vehicles.csv.")
    update_slots(active)
    return active, history


def clean_number(number):
    number = number.strip().upper().replace(" ", "").replace("-", "")
    if not (4 <= len(number) <= 15 and number.isascii() and number.isalnum()
            and not number.isalpha() and not number.isdigit()):
        raise ValueError("Use 4 to 15 letters and digits, for example UP25AB1234.")
    return number


def find_vehicle(active, key):
    """Accept a ticket such as #0001 or 1, or a registration number."""
    key = key.strip()
    if key.startswith("#"):
        key = key[1:]
    if key.isascii() and key.isdigit():
        field, value = "ticket", "#" + key.zfill(4)
    else:
        field, value = "vehicle", clean_number(key)
    for row in active:
        if row[field] == value:
            return row
    raise ValueError("No parked vehicle matches that ticket or number.")


def park_vehicle(active, history, number, category, now=None):
    number = clean_number(number)
    category = category.strip().title()
    if category not in CAPACITY:
        raise ValueError("Choose Car or Bike.")
    for row in active:
        if row["vehicle"] == number:
            raise ValueError(f"{number} is already parked in {row['slot']}.")

    for space in slot_status(active):
        if space["category"] == category and space["status"] == "Free":
            slot = space["slot"]
            break
    else:
        raise ValueError(f"All {category.lower()} slots are occupied.")

    # Include completed tickets so that numbers remain unique after a restart.
    last_id = max((int(row["ticket"][1:]) for row in active + history), default=0)
    ticket = {
        "ticket": f"#{last_id + 1:04d}",
        "vehicle": number,
        "category": category,
        "slot": slot,
        "entry_time": now or timestamp(),
        "hourly_rate": RATES[category],
    }
    write_csv("active_vehicles.csv", ACTIVE_FIELDS, active + [ticket])
    active.append(ticket)
    update_slots(active)
    return ticket


def exit_vehicle(active, history, ticket, now=None):
    if ticket not in active:
        raise ValueError("This ticket is no longer active.")
    exit_time = now or timestamp()
    seconds, hours, fee = calculate_bill(ticket["entry_time"], exit_time,
                                         ticket["hourly_rate"])
    bill = ticket.copy()
    bill.update(exit_time=exit_time, duration_seconds=seconds,
                hours_billed=hours, fee=fee)

    # Save the completed transaction before freeing its slot.
    write_csv("history.csv", HISTORY_FIELDS, history + [bill])
    history.append(bill)
    active.remove(ticket)
    write_csv("active_vehicles.csv", ACTIVE_FIELDS, active)
    update_slots(active)
    return bill
