# Interview preparation: Slimetech

A study guide for explaining this project. Keep the code open next to it and find every part that is mentioned.

## 1. What problem does it solve?

Small companies rarely notice unusual connections. Slimetech learns which connections are normal and reports what does not fit.

## 2. Why did I build it?

Write this answer in your own words, because an interviewer will notice a memorized one. Two honest starting points: this one is your own idea, so tell the story of how slime mold gave you the idea for a network monitor. It is the most personal project you have.

## 3. How does the architecture work?

A CSV file is split into 60-second windows. `SlimeNetwork.step()` handles one window at a time: it strengthens used tubes, weakens unused ones and returns alerts. `slimetech.js` does the same in the browser.

## 4. Important components

- **`slimetech.py`** The model and the command line.
- **`slimetech.js`** The same rules in JavaScript.
- **`app.js`** Draws the network.
- **`make_sample.py`** Creates the simulated office traffic.

## 5. Important functions

- **`load_windows()`** Checks the file and groups rows into time windows. After a long silence, all tubes have faded, so it skips ahead.
- **`step()`** Updates every tube and finds alerts.
- **`draw()`** Shows tube thickness in the browser.

## 6. Detection logic

A tube is one connection: source, target and port. Its thickness follows `new = 0.7 * old + 0.3 * traffic`. NEW means an unknown tube, SCAN means 10 or more new tubes from one host, and SURGE means more than 5 times the usual traffic.

## 7. Technologies and reasons

- **Python standard library:** Easy to run and read.
- **JavaScript and SVG:** Make the idea visible.
- **CSV:** Works with exports from many tools.

## 8. Which security problems does it address?

It can show malware contacting a new server, scans, and large data theft.

## 9. Limitations

- Prototype, tested only on simulated data
- Traffic that grows slowly is never reported
- An attack during learning becomes normal
- New but harmless connections also cause alerts

## 10. What would I improve next?

Compare each tube with its value from a week ago as well, to notice slow growth.

## 11. Ten interview questions

**1. Is this really slime mold?**

It is inspired by it. The mathematics is an exponential moving average, which is a standard method. The biology is a way to think about it and show it.

**2. Why does a surge count only up to 5 times the normal value?**

Otherwise one large transfer would teach the model that large transfers are normal.

**3. What does DECAY do?**

It controls how fast the model adapts. A high value learns and forgets quickly.

**4. How would an attacker avoid it?**

By increasing traffic by less than 5 times per step. In my audit, traffic grew almost 200,000 times without an alert.

**5. How long does a tube live without traffic?**

It loses 30 percent per window. A tube of 10,000 bytes is gone after about 26 windows.

**6. Why does learning take 5 windows?**

It is a simple choice for the sample. A real network needs at least a week, because weekends differ.

**7. How would you use it in a company?**

Feed it with flow data from the firewall or router, not from every computer.

**8. How do you know that both versions agree?**

They were run on the same sample and gave identical alerts.

**9. What would AI add?**

It could explain alerts in plain words. Detection should still work without it.

**10. Tell me about a bug you fixed.**

Two rows that were years apart made the program loop through millions of empty minutes. Now it stops after 100, because every tube has faded by then.

## 12. Five changes to make yourself

1. Set `SURGE` to 2 and explain each new alert.
2. Add a list of trusted destinations.
3. Report slow growth by comparing with the value 20 windows ago.
4. Add the name of the service for common ports.
5. Feed it with real flows from your own computer.

Commit each change yourself, with a message that says what you changed and why.
