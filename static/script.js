/**
 * script.js - controls the Nexora Workbench in the browser.
 *
 * What this file does:
 *     Handles the source editor, example selector, Run button, result tabs,
 *     and display of compiler information returned by the Flask API.
 *
 * How it works:
 *     Sends source code to /api/run, receives the compiler result as JSON,
 *     and updates the page with the program output, errors, tokens, AST,
 *     symbol information, and processing times.
 *
 * Also handles:
 *     Ctrl+Enter to execute a program and Tab to insert four spaces
 *     inside the source-code editor.
 */


// Short helper for selecting an HTML element by its ID.
const $ = (id) => document.getElementById(id);

// Keep a reference to the source editor for reading and updating its contents.
const codeEl = $("code");


/**
 * Set up the result tabs.
 *
 * When a tab is clicked, mark it as selected and show its corresponding
 * result panel while hiding the other panels.
 */
document.querySelectorAll(".tabs button").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tabs button").forEach((b) => b.setAttribute("aria-selected", b === btn));
    document.querySelectorAll(".tabpane").forEach((p) => (p.hidden = p.id !== "tab-" + btn.dataset.tab));
  });
});


/**
 * Add one table cell to a table row.
 *
 * Uses textContent so the supplied value is displayed as text rather than
 * being interpreted as HTML.
 */
function cell(tr, text) { const td = document.createElement("td"); td.textContent = text; tr.appendChild(td); }


/**
 * Convert an AST object into an indented text representation.
 *
 * The AST returned by the API is a nested object structure. This function
 * walks through its properties and child nodes recursively so that the
 * syntax tree can be displayed in a readable format.
 *
 * depth controls the indentation level of the current node.
 */
function astText(n, depth = 0) {
  const pad = "  ".repeat(depth);

  // Arrays contain multiple AST items at the same indentation level.
  if (Array.isArray(n)) return n.map((x) => astText(x, depth)).join("\n");

  // Primitive values do not contain child nodes.
  if (n === null || typeof n !== "object") return pad + JSON.stringify(n);

  // Separate simple properties from nested objects and arrays.
  const scalars = [], kids = [];
  for (const [k, v] of Object.entries(n)) {
    if (k === "node") continue;
    if (v !== null && typeof v === "object") kids.push([k, v]);
    else scalars.push(`${k}=${JSON.stringify(v)}`);
  }

  let out = pad + n.node + (scalars.length ? "  " + scalars.join("  ") : "");

  // Recursively format each child node with deeper indentation.
  for (const [k, v] of kids) out += "\n" + pad + "  " + k + ":\n" + astText(v, depth + 2);
  return out;
}


/**
 * Display the result returned by the Nexora compiler pipeline.
 *
 * Updates the compiler-stage indicators, error messages, program output,
 * timing information, token table, AST display, and symbol table.
 *
 * The result object uses the same fields returned by interpreter.run().
 */
function render(r) {

  // Update the visual status of each compiler stage.
  document.querySelectorAll(".pipeline li").forEach((li) => (li.dataset.state = r.stages[li.dataset.stage]));

  // Clear previous errors before displaying the new errors.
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

  // Display the program output or a message if successful execution produced none.
  $("output").textContent = r.output.length ? r.output.join("\n")
    : r.success ? "(program finished with no output)" : "";

  // Display the time taken by each compiler stage and the number of tokens.
  const t = r.timings_ms;
  $("timing").textContent = Object.keys(t).length
    ? Object.entries(t).map(([k, v]) => `${k} ${v} ms`).join("  ·  ") + `  ·  ${r.tokens.length} tokens`
    : "";

  // Rebuild the token table using the tokens returned by the lexer.
  const tb = $("tokens"); tb.replaceChildren();
  for (const k of r.tokens) {
    const tr = document.createElement("tr");
    cell(tr, `${k.line}:${k.column}`); cell(tr, k.type); cell(tr, k.lexeme);
    tb.appendChild(tr);
  }

  // Display the AST, or explain that parsing did not produce one.
  $("ast").textContent = r.ast ? astText(r.ast) : "No syntax tree: the program failed before parsing finished.";

  // Rebuild the symbol table with variable names and their types.
  const sb = $("symbols"); sb.replaceChildren();
  for (const [name, type] of Object.entries(r.symbols)) {
    const tr = document.createElement("tr"); cell(tr, name); cell(tr, type); sb.appendChild(tr);
  }

  // Add function names, parameters, and inferred return types to the same table.
  for (const [name, f] of Object.entries(r.functions)) {
    const tr = document.createElement("tr");
    cell(tr, `${name}(${f.params.join(", ")})`); cell(tr, "function → " + f.returns);
    sb.appendChild(tr);
  }
}


/**
 * Execute the source code currently inside the editor.
 *
 * Sends the code to the Flask /api/run endpoint and passes the returned
 * compiler result to render(). Displays a connection error if the request
 * cannot be completed.
 */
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
    // Always enable the Run button again after the request finishes.
    $("run").disabled = false;
  }
}


// Connect the Run button to the program-execution function.
$("run").addEventListener("click", runCode);


/**
 * Handle keyboard shortcuts inside the source editor.
 *
 * Ctrl+Enter executes the current program.
 * Tab inserts four spaces instead of moving focus away from the editor.
 */
codeEl.addEventListener("keydown", (e) => {
  if (e.ctrlKey && e.key === "Enter") { e.preventDefault(); runCode(); }
  if (e.key === "Tab") {
    e.preventDefault();
    const s = codeEl.selectionStart;
    codeEl.setRangeText("    ", s, codeEl.selectionEnd, "end");
  }
});


/**
 * Load the available Nexora examples when the page starts.
 *
 * Requests the example list from Flask, fills the dropdown, and loads the
 * selected example into the source editor. The first example is loaded
 * automatically when the list is not empty.
 */
(async () => {
  const list = await (await fetch("/api/examples")).json();
  const sel = $("examples");
  for (const ex of list) sel.add(new Option(ex.name, ex.name));
  const load = () => { codeEl.value = list.find((x) => x.name === sel.value).code; };
  sel.addEventListener("change", load);
  if (list.length) { load(); }
})();