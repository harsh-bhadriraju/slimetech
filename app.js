let timer;
function draw(net, alerts) {
  const pairs = new Map(); // ports are merged so the picture stays readable
  for (const [tube, thick] of net.tubes) {
    const [src, rest] = tube.split(" -> "), dst = rest.slice(0, rest.lastIndexOf(":"));
    const key = src + "|" + dst, p = pairs.get(key) || { src, dst, thick: 0, hot: false };
    p.thick += thick;
    p.hot ||= alerts.some(([k, m]) => k === "SCAN" ? m.startsWith(src + " ") && thick < 1000 : m.startsWith(tube + " "));
    pairs.set(key, p);
  }
  const list = [...pairs.values()].sort((a, b) => b.thick - a.thick).slice(0, 60);
  const left = [...new Set(list.map(p => p.src))].sort(), right = [...new Set(list.map(p => p.dst))].sort();
  const H = Math.max(left.length, right.length, 3) * 62 + 20, NS = "http://www.w3.org/2000/svg";
  const y = (arr, v) => (arr.indexOf(v) + 1) * H / (arr.length + 1);
  const svg = document.createElementNS(NS, "svg");
  svg.setAttribute("viewBox", `0 0 800 ${H}`);
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", `${left.length} sources connected to ${right.length} destinations`);
  const add = (tag, attrs, text) => {
    const n = document.createElementNS(NS, tag);
    for (const k in attrs) n.setAttribute(k, attrs[k]);
    if (text) n.textContent = text;
    svg.append(n);
  };
  list.forEach(p => {
    const a = y(left, p.src), b = y(right, p.dst);
    add("path", { d: `M170 ${a} C400 ${a} 400 ${b} 630 ${b}`, "stroke-width": Math.max(1.5, Math.log2(p.thick + 1) - 5) * 1.3, class: p.hot ? "hot" : "" });
  });
  left.forEach(n => { add("circle", { cx: 170, cy: y(left, n), r: 8 }); add("text", { x: 152, y: y(left, n) + 4, "text-anchor": "end" }, n); });
  right.forEach(n => { add("circle", { cx: 630, cy: y(right, n), r: 8 }); add("text", { x: 648, y: y(right, n) + 4 }, n); });
  $("net").replaceChildren(svg);
}
function run(text) {
  clearInterval(timer);
  $("alerts").replaceChildren();
  $("none").hidden = false;
  let windows;
  try { windows = loadWindows(text); }
  catch (e) { $("status").textContent = "Could not read the file"; $("net").replaceChildren(el("p", e.message, "high")); return; }
  const net = new SlimeNetwork();
  let i = 0;
  const tick = () => {
    const [w, flows] = windows[i], alerts = net.step(flows);
    $("status").textContent = `Minute ${w}: ${i < net.learnWindows ? "learning normal traffic" : "watching"}`;
    draw(net, alerts);
    alerts.forEach(([kind, msg]) => {
      const li = el("li");
      li.append(el("span", kind + " ", "high"), document.createTextNode(`minute ${w}: ${msg}`));
      $("alerts").append(li);
      $("none").hidden = true;
    });
    if (++i >= windows.length) { clearInterval(timer); $("status").textContent = `Finished ${windows.length} minutes of traffic`; }
  };
  timer = setInterval(tick, Math.min(900, 20000 / windows.length));
  tick();
}
$("play").onclick = async () => {
  try {
    const r = await fetch("sample_data/office.csv");
    if (!r.ok) throw new Error();
    run(await r.text());
  } catch { $("status").textContent = "Could not load the sample. Please try again."; }
};
$("file").onchange = async e => { if (e.target.files[0]) run(await e.target.files[0].text()); };
