"""Terminal displays and summaries. Only completed visits count as revenue."""

from billing import duration_text
from parking import CAPACITY, slot_status

LINE = "-" * 72


def heading(title):
    print("\n" + LINE)
    print(f"  PARKFLOW    /    {title.upper()}")
    print(LINE)


def show_ticket(record):
    is_bill = "fee" in record
    heading("Exit receipt" if is_bill else "Parking ticket")
    print(f"  Ticket    {record['ticket']:<20}  Slot       {record['slot']}")
    print(f"  Vehicle   {record['vehicle']:<20}  Category   {record['category']}")
    print(f"  Entry     {record['entry_time']:<20}  Rate       Rs. {record['hourly_rate']}/hour")
    if is_bill:
        print(f"  Exit      {record['exit_time']:<20}  Duration   "
              f"{duration_text(record['duration_seconds'])}")
        print(LINE)
        print(f"  {record['hours_billed']} hour(s) x Rs. {record['hourly_rate']}"
              f"                          TOTAL DUE   Rs. {record['fee']}")
        print(f"  Slot {record['slot']} is now free.")
    else:
        print("  Each started hour is billed. Minimum charge is one hour.")
    print(LINE)


def show_slots(active):
    heading("Parking spaces")
    spaces = slot_status(active)
    for category, count in CAPACITY.items():
        group = [s for s in spaces if s["category"] == category]
        free = sum(s["status"] == "Free" for s in group)
        print(f"  {category.upper()}S    {free} of {count} free")
        for i in range(0, count, 3):
            cells = []
            for space in group[i:i + 3]:
                label = space["vehicle"] or "Free"
                cells.append(f"{space['slot']}  {label:<15}")
            print("  " + "   ".join(cells))
        print()


def show_active(active):
    heading("Parked vehicles")
    if not active:
        print("  The parking area is empty.")
        return
    print(f"  {'Ticket':<10}{'Vehicle':<18}{'Type':<9}{'Slot':<8}Entry time")
    for row in active:
        print(f"  {row['ticket']:<10}{row['vehicle']:<18}{row['category']:<9}"
              f"{row['slot']:<8}{row['entry_time']}")


def select_history(history, day):
    if not day:
        return history
    return [row for row in history if row["exit_time"][:10] == day]


def show_history(history, day):
    heading("Completed visits  /  " + (day or "All dates"))
    visits = select_history(history, day)
    if not visits:
        print("  No completed visits for this period.")
        return
    print(f"  {'Ticket':<9}{'Vehicle':<17}{'Slot':<6}{'Exit time':<21}"
          f"{'Hours':>6}{'Rs.':>9}")
    for row in reversed(visits):
        print(f"  {row['ticket']:<9}{row['vehicle']:<17}{row['slot']:<6}"
              f"{row['exit_time']:<21}{row['hours_billed']:>6}{row['fee']:>9}")
    print(LINE)
    print(f"  {len(visits)} visit(s)    |    Billed hours shown    |    "
          f"Total Rs. {sum(row['fee'] for row in visits)}")


def show_report(active, history, day):
    heading("Current occupancy")
    total = sum(CAPACITY.values())
    for category, count in CAPACITY.items():
        used = sum(row["category"] == category for row in active)
        print(f"  {category:<8} {used:>2} of {count} occupied     {count - used:>2} free")
    print(f"  Total    {len(active):>2} of {total} occupied     "
          f"{total - len(active):>2} free     {len(active) / total:.0%} occupied")

    heading("Revenue by exit date  /  " + (day or "All dates"))
    visits = select_history(history, day)
    for category in CAPACITY:
        fees = [row["fee"] for row in visits if row["category"] == category]
        print(f"  {category:<8} {len(fees):>4} exit(s)     Rs. {sum(fees)}")
    print(LINE)
    print(f"  Total    {len(visits):>4} exit(s)     Rs. {sum(row['fee'] for row in visits)}")
