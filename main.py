"""PARKFLOW - Class XI Computer Science project. Run this file to start."""

import csv
import os
from datetime import date
from getpass import getpass

from billing import RATES
from parking import CAPACITY, exit_vehicle, find_vehicle, load_records, park_vehicle
from reports import (heading, show_active, show_history, show_report,
                     show_slots, show_ticket)


def menu(active):
    heading("Vehicle parking management")
    for category, count in CAPACITY.items():
        used = sum(row["category"] == category for row in active)
        print(f"  {category:<6}  {count - used:>2} / {count} free    Rs. {RATES[category]} per started hour")
    print("""
  1   Park a vehicle                 5   Vehicle exit and bill
  2   View parking spaces            6   Transaction history
  3   List parked vehicles           7   Occupancy and revenue
  4   Find a vehicle                 0   Quit
""")
    return input("  Select an option [0-7] > ").strip()


def register(active, history):
    heading("Vehicle entry")
    number = input("  Registration number > ")
    choice = input("  Vehicle type [1 Car / 2 Bike] > ").strip()
    category = {"1": "Car", "2": "Bike"}.get(choice, choice)
    ticket = park_vehicle(active, history, number, category)
    show_ticket(ticket)


def lookup(active):
    key = input("  Ticket ID or registration number > ")
    return find_vehicle(active, key)


def checkout(active, history):
    heading("Vehicle exit")
    ticket = lookup(active)
    show_ticket(ticket)
    answer = input("  Close this ticket and release the slot? [y/N] > ")
    if answer.strip().lower() in ("y", "yes"):
        bill = exit_vehicle(active, history, ticket)
        show_ticket(bill)
    else:
        print("  Exit cancelled. The vehicle is still parked.")


def report_date():
    # The teacher or operator can enable the optional report PIN before startup.
    pin = os.environ.get("PARKFLOW_REPORT_PIN")
    if pin and getpass("  Report PIN > ") != pin:
        raise ValueError("Incorrect report PIN.")
    day = input("  Exit date [YYYY-MM-DD / T for today / Enter for all] > ").strip()
    if day.upper() == "T":
        return date.today().isoformat()
    if day:
        try:
            if date.fromisoformat(day).isoformat() != day:
                raise ValueError
        except ValueError:
            raise ValueError("Enter a valid date in YYYY-MM-DD format.") from None
    return day


def main():
    try:
        active, history = load_records()
        while True:
            choice = menu(active)
            try:
                if choice == "1":
                    register(active, history)
                elif choice == "2":
                    show_slots(active)
                elif choice == "3":
                    show_active(active)
                elif choice == "4":
                    show_ticket(lookup(active))
                elif choice == "5":
                    checkout(active, history)
                elif choice == "6":
                    show_history(history, report_date())
                elif choice == "7":
                    show_report(active, history, report_date())
                elif choice == "0":
                    print("  PARKFLOW closed. Records are saved.")
                    break
                else:
                    print("  Please choose a number from 0 to 7.")
            except ValueError as error:
                print("  " + str(error))
    except (OSError, csv.Error, ValueError) as error:
        print("\n  Could not access the parking records:", error)
        print("  Close any open CSV files and check the data folder.")
        print("  Restart PARKFLOW and verify the last ticket before trying again.")
        return 1
    except (EOFError, KeyboardInterrupt):
        print("\n  PARKFLOW closed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
