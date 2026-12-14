## Module 1 - FCFS, SJF and SRTF  (owner: <YOUR FULL NAME>, <index number>)

Install:  `pip install -r requirements.txt`   (Python 3.9+)

Run all three algorithms on one input, with step-by-step trace, comparison table and chart:
    python module1_fcfs_sjf.py --file data/test1_classic.csv --plot

Options: `--algo fcfs|sjf|srtf|all`, `--no-log`, `--save chart.png`,
live parameter change: `--set P2.burst=10` or `--set P3.arrival=0` (repeatable).

Input: CSV `pid,arrival,burst` or JSON `{"processes":[{"pid":..,"arrival":..,"burst":..}]}`.
Test files: test1_classic.csv (textbook example), test2_edge_idle_ties.csv (idle CPU gaps,
simultaneous arrivals, equal bursts), test3_convoy.json (long job first -> convoy effect).

Test:  `python -m unittest discover -s tests -v`

Tie rules: FCFS arrival then input order; SJF burst, arrival, input order;
SRTF remaining time, running process keeps the CPU on a tie, arrival, input order.
