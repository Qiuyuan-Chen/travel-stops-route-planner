// Run the project's Python in a worker so the page stays responsive during search.
const cdn = "https://cdn.jsdelivr.net/pyodide/v0.27.7/full/";
const files = ["places.py", "routes.py", "data/places.csv", "tests/test_routes.py",
               "SPEC.md", "web/browser_planner.py"];
let python;

async function readProjectFile(path) {
  const response = await fetch("../" + path);
  if (!response.ok) throw new Error("Could not read " + path);
  return [path, await response.text()];
}

async function boot() {
  const source = Promise.all(files.map(readProjectFile));
  const {loadPyodide} = await import(cdn + "pyodide.mjs");
  python = await loadPyodide({indexURL: cdn});
  const root = python.FS.cwd() + "/";
  for (const dir of ["data", "tests", "web"]) python.FS.mkdirTree(root + dir);
  for (const [path, text] of await source) python.FS.writeFile(root + path, text);
  python.runPython("import sys, json\nsys.path.insert(0, 'web')\nimport browser_planner as planner");
  const initial = python.runPython("json.dumps(planner.initial_data())");
  postMessage({type: "ready", data: JSON.parse(initial)});
}

async function handle({type, args, id}) {
  if (type === "test") {
    await python.loadPackage(["pytest", "packaging"]);
  }
  // Only pass serialized data into Python. User input never becomes code.
  python.globals.set("payload", JSON.stringify(args));
  const calls = {search: "planner.find", route: "planner.plan", test: "planner.check"};
  const value = python.runPython("json.dumps(" + calls[type] + "(*json.loads(payload)))");
  postMessage({type, id, data: JSON.parse(value)});
}

onmessage = event => handle(event.data).catch(error => {
  postMessage({type: "error", task: event.data.type, error: String(error)});
});
boot().catch(error => postMessage({type: "error", task: "boot", error: error.stack || error.message || JSON.stringify(error)}));
