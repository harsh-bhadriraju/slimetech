# Slimetech

![CI](https://github.com/harsh-bhadriraju/slimetech/actions/workflows/ci.yml/badge.svg)

A small network traffic monitor inspired by slime mold.

Slime mold thickens the tubes that carry food and lets unused tubes shrink.
Slimetech treats every network connection the same way: regular traffic keeps a
tube thick, unused tubes fade, and traffic that does not fit raises an alert.

**[Open the live demo](https://harsh-bhadriraju.github.io/slimetech/)**

## Run it

Needs Python 3.8 or newer. Nothing else to install.

```
python slimetech.py sample_data/office.csv
```

Output on the included sample, which is simulated traffic with three planted events:

```
[window 7] NEW   10.0.0.12 -> 203.0.113.50:4444 was never seen before or has faded away
[window 9] SCAN  10.0.0.13 opened 25 new connections in one window
[window 11] SURGE 10.0.0.11 -> 10.0.0.2:443 sent 908843 bytes, usual is about 10083

3 alert(s). Thickest tubes:
  10.0.0.11 -> 10.0.0.2:443             22182 bytes/window
  10.0.0.12 -> 10.0.0.2:443              9829 bytes/window
  10.0.0.13 -> 10.0.0.2:443              9277 bytes/window
  10.0.0.11 -> 10.0.0.3:53                331 bytes/window
  10.0.0.12 -> 10.0.0.3:53                324 bytes/window
```

## What it detects

| Alert | Meaning |
|---|---|
| NEW | A connection not seen before, or one that had faded away |
| SCAN | One host opened 10 or more new connections in one window |
| SURGE | A connection carried over 5 times its usual traffic |

## How it works

1. Traffic is grouped into 60-second windows.
2. The first 5 windows are used only for learning.
3. Each tube's thickness is then updated: `new = 0.7 * old + 0.3 * traffic`.
   This is an exponential moving average, a standard way to model "normal".

Input is a CSV file with the columns `time,src,dst,port,bytes`.

The live demo (`slimetech.js`) uses the same rules in the browser, so files you open are not uploaded.

**Category:** Threat Detection

## Problem

Small companies rarely have tools or staff to notice unusual connections on their network.

## Key features

- Learns normal connections by itself
- Finds new connections, scans and surges
- Shows the network as living tubes in the browser

## Technologies

Python standard library, plus JavaScript for the live demo.

## Architecture

```mermaid
flowchart LR
  A[CSV traffic log] --> B[60-second windows]
  B --> C[Tubes grow or fade]
  C --> D[NEW, SCAN and SURGE alerts]
```

## Screenshot

![Slimetech during a port scan](screenshots/demo.png)

## Limitations

- Prototype, tested only on simulated data. Not ready to protect a real network.
- Reads CSV files, not live traffic.
- An attack during the learning phase is learned as normal.
- Slow attacks that grow gradually can avoid the SURGE alert.
- New but harmless connections also raise alerts.

## Next steps

- [ ] Convert Wireshark captures into the CSV format
- [ ] Test on a public intrusion detection dataset and measure false alarms
- [ ] Read live traffic

## Tests

```
python -m unittest
```

## Interview preparation

A beginner-friendly explanation of the code is in [INTERVIEW_PREPARATION.md](INTERVIEW_PREPARATION.md).

## Ethical and legal notice

For education and defense only. Analyze only logs, links and data that you own or have permission to use.

## License

[MIT](LICENSE)
