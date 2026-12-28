"""Create sample_data/office.csv: simulated office traffic with three planted events."""
import csv
import random

random.seed(7)
rows = []
for minute in range(12):
    t = minute * 60
    for pc in (11, 12, 13):
        rows.append((t + pc, f"10.0.0.{pc}", "10.0.0.2", 443, random.randint(8000, 12000)))
        rows.append((t + pc + 20, f"10.0.0.{pc}", "10.0.0.3", 53, random.randint(200, 400)))
# 203.0.113.x is reserved for documentation, so it is not a real host.
rows.append((7 * 60 + 5, "10.0.0.12", "203.0.113.50", 4444, 900))       # unknown host
rows += [(9 * 60 + 1, "10.0.0.13", "10.0.0.2", p, 60) for p in range(20, 45)]  # port scan
rows.append((11 * 60 + 40, "10.0.0.11", "10.0.0.2", 443, 900000))       # huge transfer
with open("sample_data/office.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["time", "src", "dst", "port", "bytes"])
    w.writerows(sorted(rows))
