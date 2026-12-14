## Module 1 - FCFS, SJF and SRTF  (owner: <Atise Marvin Elipklim>, <225IT02000158>)

Install:  `pip install -r requirements.txt`   (Python 3.9+)

Run all three algorithms on one input, with step-by-step trace, comparison table and chart:
python module1\_fcfs\_sjf.py --file data/test1\_classic.csv --plot

Options: `--algo fcfs|sjf|srtf|all`, `--no-log`, `--save chart.png`,
live parameter change: `--set P2.burst=10` or `--set P3.arrival=0` (repeatable).

Input: CSV `pid,arrival,burst` or JSON `{"processes":\\\[{"pid":..,"arrival":..,"burst":..}]}`.
Test files: test1\_classic.csv (textbook example), test2\_edge\_idle\_ties.csv (idle CPU gaps,
simultaneous arrivals, equal bursts), test3\_convoy.json (long job first -> convoy effect).

Test:  `python -m unittest discover -s tests -v`

Tie rules: FCFS arrival then input order; SJF burst, arrival, input order;
SRTF remaining time, running process keeps the CPU on a tie, arrival, input order.

\### Results (average waiting / turnaround time)



| Input | FCFS | SJF | SRTF |

|---|---|---|---|

| test1\_classic.csv | 8.75 / 15.25 | 7.75 / 14.25 | 6.50 / 13.00 |

| test2\_edge\_idle\_ties.csv | 2.17 / 4.17 | 1.50 / 3.50 | 1.33 / 3.33 |

| test3\_convoy.json | 20.60 / 28.00 | 20.20 / 27.60 | 4.60 / 12.00 |



SRTF gives the lowest waiting time on every input. FCFS suffers most on the convoy input,

where one long job arrives first and every short job waits behind it.

