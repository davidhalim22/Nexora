const $ = (id) => document.getElementById(id);
const codeEl = $("code");

document.querySelectorAll(".tabs button").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tabs button").forEach((b) => b.setAttribute("aria-selected", b === btn));
    document.querySelectorAll(".tabpane").forEach((p) => (p.hidden = p.id !== "tab-" + btn.dataset.tab));
  });
});

function cell(tr, text) { const td = document.createElement("td"); td.textContent = text; tr.appendChild(td); }

function astText(n, depth = 0) {
  const pad = "  ".repeat(depth);
  if (Array.isArray(n)) return n.map((x) => astText(x, depth)).join("\n");
  if (n === null || typeof n !== "object") return pad + JSON.stringify(n);
  const scalars = [], kids = [];
  for (const [k, v] of Object.entries(n)) {
    if (k === "node") continue;
    if (v !== null && typeof v === "object") kids.push([k, v]);
    else scalars.push(`${k}=${JSON.stringify(v)}`);
  }
  let out = pad + n.node + (scalars.length ? "  " + scalars.join("  ") : "");
  for (const [k, v] of kids) out += "\n" + pad + "  " + k + ":\n" + astText(v, depth + 2);
  return out;
}

function render(r) {
  document.querySelectorAll(".pipeline li").forEach((li) => (li.dataset.state = r.stages[li.dataset.stage]));

  const errBox = $("errors");
  errBox.replaceChildren();
  for (const e of r.errors) {
    const d = document.createElement("div");
    d.className = "err";
    const b = document.createElement("b");
    b.textContent = `${e.stage} error`;
    d.append(b, ` — line ${e.line}, column ${e.column}`);
    const m = document.createElement("small");
    m.textContent = e.message;
    d.appendChild(m);
    errBox.appendChild(d);
  }

  $("output").textContent = r.output.length ? r.output.join("\n")
    : r.success ? "(program finished with no output)" : "";

  const t = r.timings_ms;
  $("timing").textContent = Object.keys(t).length
    ? Object.entries(t).map(([k, v]) => `${k} ${v} ms`).join("  ·  ") + `  ·  ${r.tokens.length} tokens`
    : "";

  const tb = $("tokens"); tb.replaceChildren();
  for (const k of r.tokens) {
    const tr = document.createElement("tr");
    cell(tr, `${k.line}:${k.column}`); cell(tr, k.type); cell(tr, k.lexeme);
    tb.appendChild(tr);
  }
  $("ast").textContent = r.ast ? astText(r.ast) : "No syntax tree: the program failed before parsing finished.";
  const sb = $("symbols"); sb.replaceChildren();
  for (const [name, type] of Object.entries(r.symbols)) {
    const tr = document.createElement("tr"); cell(tr, name); cell(tr, type); sb.appendChild(tr);
  }
  for (const [name, f] of Object.entries(r.functions)) {
    const tr = document.createElement("tr");
    cell(tr, `${name}(${f.params.join(", ")})`); cell(tr, "function → " + f.returns);
    sb.appendChild(tr);
  }
}

async function runCode() {
  $("run").disabled = true;
  try {
    const res = await fetch("/api/run", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code: codeEl.value }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Request failed");
    render(data);
  } catch (err) {
    $("errors").textContent = "Could not reach the server: " + err.message;
  } finally {
    $("run").disabled = false;
  }
}

$("run").addEventListener("click", runCode);
codeEl.addEventListener("keydown", (e) => {
  if (e.ctrlKey && e.key === "Enter") { e.preventDefault(); runCode(); }
  if (e.key === "Tab") {
    e.preventDefault();
    const s = codeEl.selectionStart;
    codeEl.setRangeText("    ", s, codeEl.selectionEnd, "end");
  }
});

(async () => {
  const list = await (await fetch("/api/examples")).json();
  const sel = $("examples");
  for (const ex of list) sel.add(new Option(ex.name, ex.name));
  const load = () => { codeEl.value = list.find((x) => x.name === sel.value).code; };
  sel.addEventListener("change", load);
  if (list.length) { load(); }
})();