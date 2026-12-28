"""Slimetech: a network traffic monitor inspired by slime mold.

Slime mold thickens the tubes that carry food and lets unused tubes shrink.
Here every connection (source -> destination:port) is a tube:
  * regular traffic keeps a tube thick
  * unused tubes shrink and disappear
  * traffic that does not match the learned network raises an alert
"""
import argparse
import csv
import math
import sys
from collections import defaultdict

DECAY = 0.3        # how quickly tubes adapt (0 = never, 1 = instantly)
SURGE = 5.0        # alert when traffic is this many times the tube thickness
FANOUT = 10        # this many new tubes from one host looks like a scan
MIN_BYTES = 1000   # tubes thinner than this never raise a surge alert
PRUNE = 1.0        # tubes thinner than this are removed
MAX_SILENCE = 100  # after this many empty windows every tube has faded away


class SlimeNetwork:
    def __init__(self, learn_windows=5):
        self.learn_windows = learn_windows
        self.seen = 0
        self.tubes = {}  # (src, dst, port) -> thickness, in bytes per window

    def step(self, flows):
        """Process one time window: {(src, dst, port): bytes}. Return alerts."""
        alerts = []
        learning = self.seen < self.learn_windows
        new_by_host = defaultdict(list)

        for tube, size in flows.items():
            thickness = self.tubes.get(tube)
            if thickness is None:
                new_by_host[tube[0]].append(tube)
                self.tubes[tube] = float(size)
                continue
            if not learning and size > SURGE * max(thickness, MIN_BYTES):
                alerts.append(("SURGE", f"{name(tube)} sent {size} bytes, "
                                        f"usual is about {thickness:.0f}"))
                size = SURGE * thickness  # one spike must not become "normal"
            self.tubes[tube] = (1 - DECAY) * thickness + DECAY * size

        for tube in list(self.tubes):
            if tube not in flows:
                self.tubes[tube] *= 1 - DECAY
                if self.tubes[tube] < PRUNE:
                    del self.tubes[tube]

        if not learning:
            for host, new in new_by_host.items():
                if len(new) >= FANOUT:
                    alerts.append(("SCAN", f"{host} opened {len(new)} new "
                                           "connections in one window"))
                else:
                    alerts += [("NEW", f"{name(t)} was never seen before "
                                       "or has faded away") for t in new]
        self.seen += 1
        return alerts


def name(tube):
    return f"{tube[0]} -> {tube[1]}:{tube[2]}"


def load_windows(path, seconds):
    """Group CSV rows (time,src,dst,port,bytes) into fixed time windows."""
    windows = defaultdict(lambda: defaultdict(int))
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        missing = {"time", "src", "dst", "port", "bytes"} - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"missing column(s): {', '.join(sorted(missing))}")
        for row in reader:
            try:
                time, port, size = float(row["time"]), int(row["port"]), int(row["bytes"])
                if not math.isfinite(time) or not 0 <= port <= 65535 or size < 0:
                    raise ValueError
            except (TypeError, ValueError):
                raise ValueError(f"line {reader.line_num} has an invalid time, port or size") from None
            windows[int(time // seconds)][row["src"], row["dst"], port] += size
    previous = None
    for i in sorted(windows):
        if previous is not None:
            for silent in range(previous + 1, min(i, previous + 1 + MAX_SILENCE)):
                yield silent, {}
        yield i, windows[i]
        previous = i


def main():
    p = argparse.ArgumentParser(description="Slime-mold-inspired traffic monitor")
    p.add_argument("csv", help="file with columns time,src,dst,port,bytes")
    p.add_argument("--window", type=int, default=60, help="window in seconds")
    p.add_argument("--learn", type=int, default=5, help="windows used for learning")
    args = p.parse_args()
    if args.window < 1 or args.learn < 1:
        p.error("--window and --learn must be at least 1")
    try:
        run(args)
    except (OSError, ValueError) as error:
        sys.exit(f"Error: {error}")


def run(args):
    net = SlimeNetwork(args.learn)
    total = 0
    for i, flows in load_windows(args.csv, args.window):
        for kind, message in net.step(flows):
            total += 1
            print(f"[window {i}] {kind:5} {message}")
    print(f"\n{total} alert(s). Thickest tubes:")
    for tube, thick in sorted(net.tubes.items(), key=lambda x: -x[1])[:5]:
        print(f"  {name(tube):32} {thick:10.0f} bytes/window")


if __name__ == "__main__":
    main()
