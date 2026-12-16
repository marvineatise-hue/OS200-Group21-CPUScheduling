import sys
sys.path.insert(0, "src")
from rr_priority import *

procs = load_processes("data/starvation.csv")
for interval in (0, 2):
    g, f = priority_aging(procs, interval)
    low = next(p for p in f if p.pid == "Low")
    print("aging_interval", interval, "-> Low finishes at", low.completion)
