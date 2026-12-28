// Browser version of slimetech.py. Same rules, same constants.
const DECAY = 0.3, SURGE = 5, FANOUT = 10, MIN_BYTES = 1000, PRUNE = 1;

class SlimeNetwork {
  constructor(learnWindows = 5) {
    this.learnWindows = learnWindows;
    this.seen = 0;
    this.tubes = new Map(); // "src -> dst:port" -> thickness
  }
  step(flows) {
    const alerts = [], learning = this.seen < this.learnWindows, fresh = new Map();
    for (let [tube, size] of flows) {
      const old = this.tubes.get(tube);
      if (old === undefined) {
        const host = tube.split(" -> ")[0];
        fresh.set(host, [...(fresh.get(host) || []), tube]);
        this.tubes.set(tube, size);
        continue;
      }
      if (!learning && size > SURGE * Math.max(old, MIN_BYTES)) {
        alerts.push(["SURGE", `${tube} sent ${size} bytes, usual is about ${old.toFixed(0)}`]);
        size = SURGE * old; // one spike must not become "normal"
      }
      this.tubes.set(tube, (1 - DECAY) * old + DECAY * size);
    }
    for (const [tube, thick] of this.tubes) {
      if (flows.has(tube)) continue;
      if (thick * (1 - DECAY) < PRUNE) this.tubes.delete(tube);
      else this.tubes.set(tube, thick * (1 - DECAY));
    }
    if (!learning) for (const [host, tubes] of fresh) {
      if (tubes.length >= FANOUT) alerts.push(["SCAN", `${host} opened ${tubes.length} new connections in one window`]);
      else tubes.forEach(t => alerts.push(["NEW", `${t} was never seen before or has faded away`]));
    }
    this.seen++;
    return alerts;
  }
}

// CSV text (time,src,dst,port,bytes) -> [[windowNumber, Map(tube -> bytes)]]
function loadWindows(text, seconds = 60) {
  const lines = text.trim().split(/\r?\n/), head = lines.shift().split(",").map(s => s.trim());
  const at = ["time", "src", "dst", "port", "bytes"].map(c => head.indexOf(c));
  if (at.includes(-1)) throw new Error("The file needs the columns time,src,dst,port,bytes");
  const windows = new Map();
  lines.forEach((line, n) => {
    if (!line.trim()) return;
    const v = line.split(","), [time, src, dst, port, bytes] = at.map(i => (v[i] || "").trim());
    if (!src || !dst || !time || !bytes || isNaN(time) || isNaN(bytes)) throw new Error(`Line ${n + 2} is not valid`);
    const w = Math.floor(time / seconds), tube = `${src} -> ${dst}:${port}`;
    if (!windows.has(w)) windows.set(w, new Map());
    windows.get(w).set(tube, (windows.get(w).get(tube) || 0) + Number(bytes));
  });
  if (!windows.size) throw new Error("The file has no traffic rows");
  const keys = [...windows.keys()].sort((a, b) => a - b), out = [];
  if (keys.at(-1) - keys[0] > 5000) throw new Error("The time range is too long for the browser demo");
  for (let i = keys[0]; i <= keys.at(-1); i++) out.push([i, windows.get(i) || new Map()]);
  return out;
}
if (typeof module !== "undefined") module.exports = { SlimeNetwork, loadWindows };
