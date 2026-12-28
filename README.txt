PARKFLOW
Vehicle Parking Management System | Class XI Computer Science
======================================================================

RUN ON WINDOWS

1. Right-click the ZIP, choose Extract All and open the PARKFLOW folder.
2. Double-click Start_PARKFLOW.bat. The menu opens in a terminal.
3. Type a menu number and press Enter. Choose 0 to quit.

Use Python 3.8 or newer. Python 3.12 works. No pip installs or database
are needed. To run manually, open a terminal in the PARKFLOW folder
and type "py -3 main.py" on Windows or "python3 main.py" on macOS/Linux.

TRY A TWO-MINUTE DEMO

Start from an unused copy. Use fictional registration numbers.

  1   Enter UP25AB1234, then 1 for Car. Ticket #0001 gets C01.
  1   Enter UP25XY5678, then 2 for Bike. Ticket #0002 gets B01.
  2   Check that 9 car spaces and 9 bike spaces are free.
  3   View both vehicles and their entry times.
  0   Quit and reopen PARKFLOW to show that the records were saved.
  4   Enter 1 or UP25AB1234 to look up the car.
  5   Enter #0001 and confirm with Y. C01 becomes free.
  6   Press Enter for all dates to see the completed visit.
  7   Press Enter. With the bike still parked, occupancy is 5%.
      If the car stayed for an hour or less, revenue is Rs. 30.

To try again with clean data, extract the original ZIP into a new folder.

HOW IT WORKS

The first free slot in the vehicle's category is assigned automatically.
Cars use C01 to C10. Bikes use B01 to B10. Registration numbers must
contain both letters and digits, with 4 to 15 characters in total after
spaces and hyphens are removed. The program ignores letter case.

Billing uses the computer's local clock. Car parking costs Rs. 30 per
started hour and bike parking costs Rs. 15. The minimum is one hour.
A car parked for exactly 60 minutes costs Rs. 30. At 60 minutes and
one second it costs Rs. 60. The rate is saved when each vehicle enters.

History and revenue use the date of exit. Press Enter for all dates,
type T for today, or type a date such as 2026-12-01. Occupancy always
shows the vehicles currently parked. Revenue totals the bills issued
when tickets close. No payment is collected by the program.

FILES TO EXPLORE

  main.py                 Menu, prompts, searches and confirmation
  parking.py              Vehicle records, ticket IDs and slot assignment
  billing.py              Rates, elapsed time and the rounding rule
  reports.py              Tickets, receipts, history and revenue tables
  data/active_vehicles.csv  One row per open ticket
  data/history.csv          Completed visits, durations and bills
  data/slots.csv            Current status of all 20 parking spaces
  tests/test_parkflow.py    Automated checks using temporary data

To change the hourly prices, edit RATES in billing.py before opening
PARKFLOW. To change the space counts, edit CAPACITY in parking.py
when the parking area is empty.

OPERATING NOTES

Use one running copy per data folder. Close the CSV files in Excel
before running PARKFLOW. The program saves each transaction immediately
and rebuilds slots.csv from the active tickets at startup. If saving is
interrupted, reopen the program and check the ticket and history.

For a classroom demo, the reports are open by default. To require a PIN
for options 6 and 7, set PARKFLOW_REPORT_PIN in the terminal before
starting the program. For example, in Windows Command Prompt, run

  set "PARKFLOW_REPORT_PIN=2468"
  py -3 main.py

Choose your own PIN. This limits menu access only. CSV files are plain
text, so keep the data folder private and share only an empty copy.

RUN THE TESTS

From the PARKFLOW folder, run the following command on Windows.

  py -3 -m unittest discover -s tests -v

On macOS/Linux, replace "py -3" with "python3". Tests use their own
temporary files and leave your parking records alone.
