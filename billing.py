"""Hourly parking charges. All amounts are whole rupees."""

from datetime import datetime

RATES = {"Car": 30, "Bike": 15}


def timestamp():
    """Store local time to the nearest second in a readable CSV format."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def calculate_bill(entry_time, exit_time, hourly_rate):
    """Return actual seconds, hours charged and the amount due."""
    start = datetime.fromisoformat(entry_time)
    end = datetime.fromisoformat(exit_time)
    seconds = int((end - start).total_seconds())
    if seconds < 0:
        raise ValueError("Exit is before entry. Check the computer clock.")

    # Charge each started hour. For example, 3600 s costs one hour,
    # while 3601 s costs two hours. Every visit costs at least one hour.
    hours = max(1, (seconds + 3599) // 3600)
    return seconds, hours, hours * hourly_rate


def duration_text(seconds):
    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours}h {minutes:02d}m {seconds:02d}s"
