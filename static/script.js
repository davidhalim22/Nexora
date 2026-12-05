  const sb = $("symbols"); sb.replaceChildren();
  for (const [name, type] of Object.entries(r.symbols)) {
    const tr = document.createElement("tr"); cell(tr, name); cell(tr, type); sb.appendChild(tr);
  }
  for (const [name, f] of Object.entries(r.functions)) {
    const tr = document.createElement("tr");
    cell(tr, `${name}(${f.params.join(", ")})`); cell(tr, "function → " + f.returns);
    sb.appendChild(tr);
  }