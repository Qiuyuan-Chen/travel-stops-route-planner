// Browser controls and map rendering. Search and both route solvers run in Python.
const $ = id => document.getElementById(id);
const meters = value => value.toLocaleString("en-US") + " m";
const worker = new Worker("web/engine.js", {type: "module"});
const picture = new Image();
picture.src = "data/ann_arbor.png";
const sample = ["way/368014066", "way/459799480", "node/12552300476",
                "way/1078287250", "way/193357104"];
let places, saved, labels, routes = {}, method = "Shortest";
let searchID = 0, routeID = 0;

function element(tag, text, className) {
  const item = document.createElement(tag);
  if (className) item.className = className;
  if (text !== undefined) item.textContent = text;
  return item;
}

function switchPage() {
  const page = ["compare", "test"].includes(location.hash.slice(1)) ? location.hash.slice(1) : "planner";
  for (const link of document.querySelectorAll("nav a")) {
    const selected = link.hash === "#" + page;
    if (selected) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
    $(link.hash.slice(1)).hidden = !selected || !places;
  }
  if (page === "compare" && places) compare();
  window.scrollTo(0, 0);
}

function initialize(data) {
  places = data.places;
  const counts = new Map();
  for (const p of Object.values(places)) counts.set(p.name, (counts.get(p.name) || 0) + 1);
  labels = key => counts.get(places[key].name) === 1 ? places[key].name : places[key].name + " (" + key + ")";
  $("count").textContent = Object.keys(places).length + " places";
  for (const category of data.categories) $("category").add(new Option(category, category));
  $("claim").textContent = data.claim;
  $("code").textContent = data.test;
  $("loading").hidden = true;
  switchPage();
  loadExample();
  showSize();
}

function search() {
  worker.postMessage({type: "search", id: ++searchID, args: [$("query").value, $("category").value]});
}

function showResults(keys) {
  $("matches").textContent = "Matching places (" + keys.length + ")";
  $("results").replaceChildren(...keys.map(key => new Option(labels(key), key)));
  if (!$("query").value && $("category").value === "All" && keys.includes("node/4787322460")) {
    $("results").value = "node/4787322460";
  }
  $("results").disabled = keys.length === 0;
  $("empty").hidden = keys.length > 0;
  showPlace();
}

function showPlace() {
  const key = $("results").value;
  const p = places[key];
  $("selection").hidden = !p;
  if (!p) return;
  $("name").textContent = p.name;
  $("type").textContent = [p.category, p.cuisine].filter(Boolean).join(" · ");
  $("address").textContent = p.address || "Street address unavailable";
  $("coords").textContent = p.lat.toFixed(5) + ", " + p.lon.toFixed(5);
  $("source").href = "https://www.openstreetmap.org/" + key;
  const included = saved.includes(key);
  $("add").disabled = !included && saved.length >= 15;
  $("add").textContent = included ? "Remove from trip" :
    ($("add").disabled ? "15 stops saved · Remove one first" : "+ Add to trip");
}

function loadExample() {
  $("query").value = "";
  $("category").value = "All";
  search();
  changeStops(sample.filter(key => places[key]));
}

function changeStops(keys) {
  saved = keys;
  $("start").replaceChildren(...keys.map(key => new Option(labels(key), key)));
  $("start").disabled = !keys.length;
  $("clear").disabled = !keys.length;
  $("download").disabled = true;
  $("stopCount").textContent = keys.length === 1 ? "1 stop" : keys.length + " stops";
  $("insight").textContent = "Calculating…";
  showPlace();
  worker.postMessage({type: "route", id: ++routeID, args: [keys]});
}

function toggleStop(key) {
  if (saved.includes(key)) changeStops(saved.filter(k => k !== key));
  else if (saved.length < 15) changeStops([...saved, key]);
}

function summary() {
  if (!saved.length) return "Choose a place or load the example to get started.";
  if (saved.length === 1) return "Add another stop to compare visiting orders.";
  if (!routes.Shortest) return "Over nine stops, only nearest neighbor runs. A shorter order may exist.";
  const difference = routes["Nearest neighbor"].total - routes.Shortest.total;
  return difference ? "Exhaustive search saves " + meters(difference) + " over nearest neighbor."
                    : "Nearest neighbor matches the shortest distance for these stops.";
}

function listStops(container, route, editable) {
  container.replaceChildren();
  route.order.forEach((key, i) => {
    const p = places[key];
    const row = element("li", undefined, "stop");
    row.append(element("span", i + 1, "number"), element("b", p.name));
    if (editable) row.append(element("span", p.category, "small"));
    row.append(element("span", i === 0 ? "Start" : "+" + meters(route.legs[i]), "distance"));
    if (editable) {
      const remove = element("button", "×", "remove");
      remove.setAttribute("aria-label", "Remove " + labels(key));
      remove.onclick = () => toggleStop(key);
      row.append(remove);
    }
    container.append(row);
  });
}

// Use the same local map rectangle as route_map.py. Labels avoid nearby pins.
function draw(canvas, route) {
  const points = route.order.map(key => {
    const p = places[key];
    return [(p.lon + 83.812) / 0.144 * 3200, (42.328 - p.lat) / 0.096 * 2880];
  });
  const ctx = canvas.getContext("2d");
  const w = canvas.width, h = canvas.height;
  const xs = points.map(p => p[0]), ys = points.map(p => p[1]);
  const dx = Math.max(...xs) - Math.min(...xs), dy = Math.max(...ys) - Math.min(...ys);
  const scale = Math.min((w - 220) / Math.max(460, dx), (h - 124) / Math.max(156, dy));
  const x0 = w/2 - scale * (Math.min(...xs) + dx/2);
  const y0 = h/2 - scale * (Math.min(...ys) + dy/2);
  ctx.fillStyle = "#ebece3";
  ctx.fillRect(0, 0, w, h);
  ctx.drawImage(picture, x0, y0, 3200*scale, 2880*scale);
  const pins = points.map(([x, y]) => [x0 + scale*x, y0 + scale*y]);
  ctx.beginPath();
  for (const [x,y] of pins) ctx.lineTo(x,y);
  ctx.lineJoin = "round";
  for (const [color, width] of [["white", 17], ["#105949", 8]]) {
    ctx.strokeStyle = color;
    ctx.lineWidth = width;
    ctx.stroke();
  }

  ctx.textBaseline = "middle";
  ctx.textAlign = "center";
  const occupied = pins.map(([x,y]) => [x-40, y-40, x+40, y+40]);
  pins.forEach(([x,y],i) => {
    ctx.beginPath();
    ctx.arc(x,y,30,0,2*Math.PI);
    ctx.fillStyle = i ? "#105949" : "#b84520";
    ctx.fill();
    ctx.strokeStyle = "white";
    ctx.lineWidth = 5;
    ctx.stroke();
    ctx.fillStyle = "white";
    ctx.font = "bold 28px sans-serif";
    ctx.fillText(i+1,x,y+1);
    if (route.order.length > 7 || w < 1300) return;
    const name = places[route.order[i]].name;
    ctx.font = "600 25px sans-serif";
    const width = ctx.measureText(name).width + 28;
    for (const side of (x > w/2 ? [1,-1] : [-1,1])) {
      const left = x + (side === 1 ? 42 : -width-42);
      if (left < 10 || left + width > w-10) continue;
      if (occupied.some(([a,b,c,d]) => left < c && left+width > a && y-26 < d && y+26 > b)) continue;
      occupied.push([left,y-26,left+width,y+26]);
      ctx.fillStyle = "rgba(255,255,255,0.94)";
      ctx.beginPath();
      ctx.roundRect(left, y-23, width, 46, 11);
      ctx.fill();
      ctx.fillStyle = "#193d35";
      ctx.fillText(name, left + width/2, y+1);
      break;
    }
  });
  canvas.setAttribute("aria-label", route.order.map(k => places[k].name).join(" to "));
}

function renderPlanner() {
  const route = routes[method];
  $("methods").replaceChildren();
  $("stops").replaceChildren();
  $("map").hidden = !route;
  $("download").disabled = !route;
  $("insight").textContent = summary();
  if (!route) return;
  for (const [name, option] of Object.entries(routes)) {
    if (saved.length === 1 && name !== method) continue;
    const btn = element("button", name);
    btn.append(element("b", meters(option.total)));
    btn.setAttribute("aria-pressed", String(name === method));
    btn.onclick = () => {method = name; renderPlanner()};
    $("methods").append(btn);
  }
  draw($("routeMap"),route);
  listStops($("stops"), route, true);
}

function compare() {
  $("pair").replaceChildren();
  if (!saved || !Object.keys(routes).length) {
    $("comparison").textContent = "Load the example or choose stops in Plan a trip.";
    return;
  }
  $("comparison").textContent = summary();
  for (const [name, route] of Object.entries(routes)) {
    const card = element("article", undefined, "panel");
    const title = element("div", undefined, "heading");
    const exact = name === "Shortest";
    title.append(element("h2", exact ? "Exhaustive search" : name), element("strong", meters(route.total)));
    const explanation = exact ?
      "Fix the start and try every remaining order. The shortest total is guaranteed under this distance rule." :
      "Visit the closest unvisited stop at each step. A short first leg can leave an expensive last leg.";
    const map = $("map").cloneNode(true);
    map.removeAttribute("id");
    const canvas = map.querySelector("canvas");
    canvas.removeAttribute("id");
    canvas.width = 1100;
    canvas.height = 330;
    draw(canvas, route);
    const list = element("ol");
    listStops(list, route, false);
    card.append(title, element("p", explanation), map, list);
    $("pair").append(card);
  }
}

function showSize() {
  const n = Number($("size").value);
  let orders = 1;
  for (let i=2; i<n; i++) orders *= i;
  $("sizeLabel").value = n;
  $("orders").textContent = orders.toLocaleString("en-US");
  $("checks").textContent = n*(n-1)/2;
}

function downloadTrip() {
  const route = routes[method];
  const lines = ["Ann Arbor day planner", method + " | " + meters(route.total),
                 "Estimated straight-line legs, one way.", ""];
  route.order.forEach((key,i) => {
    const p = places[key];
    lines.push((i+1) + ". " + p.name + " (" + (i ? "+" + meters(route.legs[i]) : "Start") + ")",
               p.address || "Street address unavailable", "https://www.openstreetmap.org/" + key, "");
  });
  lines.push("Data © OpenStreetMap contributors, ODbL. https://www.openstreetmap.org/copyright");
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([lines.join("\n")], {type:"text/plain;charset=utf-8"}));
  link.download = "ann-arbor-trip.txt";
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
}

function showError(error) {
  console.error(error);
  $("loading").hidden = true;
  $("problem").hidden = false;
}

worker.onmessage = async ({data: {type, id, data, task, error}}) => {
  if (type === "ready") {
    try {await picture.decode(); initialize(data)} catch (e) {showError(e)}
  } else if (type === "route" && id === routeID) {
    routes = data;
    method = routes.Shortest ? "Shortest" : "Nearest neighbor";
    renderPlanner();
    if (location.hash === "#compare") compare();
  } else if (type === "search" && id === searchID) {
    showResults(data);
  } else if (type === "test" || task === "test") {
    $("run").disabled = false;
    $("output").className = data?.status === 0 ? "passed" : "failed";
    $("output").textContent = error || "test_greedy_trap\n" + data.output;
  } else if (type === "error") showError(error);
};
worker.onerror = showError;
$("retry").onclick = () => location.reload();
$("query").oninput = search;
$("category").onchange = search;
$("results").onchange = showPlace;
$("start").onchange = () => {
  const key = $("start").value;
  changeStops([key, ...saved.filter(k => k !== key)]);
};
$("add").onclick = () => toggleStop($("results").value);
$("example").onclick = document.querySelector(".example").onclick = loadExample;
$("clear").onclick = () => changeStops([]);
$("download").onclick = downloadTrip;
$("size").oninput = showSize;
$("run").onclick = () => {
  $("run").disabled = true;
  $("output").className = "";
  $("output").textContent = "Running pytest…";
  worker.postMessage({type:"test",args:[]});
};
window.onhashchange = switchPage;
switchPage();
