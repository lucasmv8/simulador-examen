const NOMBRE_TIPO = {
  none: "None", bool: "bool", int: "int", float: "float", str: "str",
  list: "lista", tuple: "tupla", dict: "dict", set: "set", repr: "objeto", corte: "…",
};
const ESCALARES = new Set(["none", "bool", "int", "float", "str"]);

function esc(texto) {
  return String(texto ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function reprPython(v) {
  switch (v.t) {
    case "none": return "None";
    case "bool": return v.v ? "True" : "False";
    case "int": return String(v.v);
    case "float": return v.v;
    case "str": return `'${v.v.replace(/\\/g, "\\\\").replace(/'/g, "\\'").replace(/\n/g, "\\n")}'`;
    case "list": return `[${v.v.map(reprPython).join(", ")}]`;
    case "tuple": return v.v.length === 1 ? `(${reprPython(v.v[0])},)` : `(${v.v.map(reprPython).join(", ")})`;
    case "set": return v.v.length ? `{${v.v.map(reprPython).join(", ")}}` : "set()";
    case "dict": return `{${v.v.map(([k, x]) => `${reprPython(k)}: ${reprPython(x)}`).join(", ")}}`;
    case "corte": return "…";
    default: return v.v;
  }
}

function clave(v) {
  return JSON.stringify(normalizado(v));
}

function normalizado(v) {
  if (v.t === "dict") return { t: "dict", v: v.v.map(([k, x]) => [clave(k), normalizado(x)]).sort((a, b) => (a[0] < b[0] ? -1 : 1)) };
  if (Array.isArray(v.v)) return { t: v.t, v: v.v.map(normalizado) };
  return v;
}

function iguales(a, b) {
  return clave(a) === clave(b);
}

function esMatriz(v) {
  if (!v || v.t !== "list" || !v.v.length) return false;
  return v.v.every((fila) => fila.t === "list" && fila.v.length && fila.v.every((c) => ESCALARES.has(c.t)));
}

function celdaTexto(c) {
  return c.t === "str" && c.v.length <= 3 ? c.v : reprPython(c);
}

function grilla(m, otra) {
  const filas = m.v.map((fila, i) => `<tr>${fila.v.map((c, j) => {
    const par = otra?.v[i]?.v?.[j];
    const distinta = otra && (!par || !iguales(c, par));
    return `<td class="${distinta ? "distinta" : ""}">${esc(celdaTexto(c))}</td>`;
  }).join("")}</tr>`).join("");
  return `<table class="grilla">${filas}</table>`;
}

function dimension(m) {
  const columnas = Math.max(...m.v.map((f) => f.v.length));
  return `${m.v.length}×${columnas}`;
}

function valorHtml(v, otro) {
  if (esMatriz(v) && v.v.length <= 30) return grilla(v, otro && esMatriz(otro) ? otro : null);
  return `<code class="valor">${esc(reprPython(v))}</code>`;
}

function notaTipos(obtenido, esperado) {
  if (obtenido.t === esperado.t) return "";
  if (obtenido.t === "none") return `<div class="nota-tipo">Tu código devolvió <code>None</code>; se esperaba ${NOMBRE_TIPO[esperado.t] || esperado.t}.</div>`;
  return `<div class="nota-tipo">Tipos distintos: obtuviste <strong>${NOMBRE_TIPO[obtenido.t] || obtenido.t}</strong>, se esperaba <strong>${NOMBRE_TIPO[esperado.t] || esperado.t}</strong>.</div>`;
}

function comparacionDict(obtenido, esperado) {
  const mapaObt = new Map(obtenido.v.map(([k, x]) => [clave(k), [k, x]]));
  const mapaEsp = new Map(esperado.v.map(([k, x]) => [clave(k), [k, x]]));
  const claves = [...mapaEsp.keys(), ...[...mapaObt.keys()].filter((k) => !mapaEsp.has(k))];
  const notas = [];
  const filas = claves.map((k) => {
    const obt = mapaObt.get(k);
    const esp = mapaEsp.get(k);
    const k_ = (esp || obt)[0];
    if (!obt) {
      const gemela = [...mapaObt.values()].find(([ko]) => !mapaEsp.has(clave(ko)) && String(ko.v) === String(k_.v));
      if (gemela) notas.push(`La clave ${esc(reprPython(k_))} la tienes como ${NOMBRE_TIPO[gemela[0].t]} (${esc(reprPython(gemela[0]))}); se esperaba ${NOMBRE_TIPO[k_.t]}.`);
      return `<tr class="mal"><td><code>${esc(reprPython(k_))}</code></td><td class="falta">no está</td><td>${valorHtml(esp[1])}</td></tr>`;
    }
    if (!esp) return `<tr class="mal"><td><code>${esc(reprPython(k_))}</code></td><td>${valorHtml(obt[1])}</td><td class="falta">no debería estar</td></tr>`;
    const ok = iguales(obt[1], esp[1]);
    return `<tr class="${ok ? "bien" : "mal"}"><td><code>${esc(reprPython(k_))}</code>${ok ? ' <span class="ok">✓</span>' : ""}</td>
      <td>${valorHtml(obt[1], esp[1])}</td><td>${valorHtml(esp[1], obt[1])}</td></tr>`;
  });
  return `${notas.map((n) => `<div class="nota-tipo">${n}</div>`).join("")}
    <table class="comparacion"><thead><tr><th>clave</th><th>obtuviste</th><th>esperaba</th></tr></thead><tbody>${filas.join("")}</tbody></table>`;
}

function comparacionLista(obtenido, esperado) {
  const largo = Math.max(obtenido.v.length, esperado.v.length);
  const filas = [];
  for (let i = 0; i < largo; i++) {
    const obt = obtenido.v[i];
    const esp = esperado.v[i];
    const ok = obt && esp && iguales(obt, esp);
    filas.push(`<tr class="${ok ? "bien" : "mal"}"><td>${i}${ok ? ' <span class="ok">✓</span>' : ""}</td>
      <td>${obt ? valorHtml(obt, esp) : '<span class="falta">no está</span>'}</td>
      <td>${esp ? valorHtml(esp, obt) : '<span class="falta">no debería estar</span>'}</td></tr>`);
  }
  const notaLargo = obtenido.v.length !== esperado.v.length
    ? `<div class="nota-tipo">Largo distinto: obtuviste ${obtenido.v.length} elementos, se esperaban ${esperado.v.length}.</div>` : "";
  return `${notaLargo}<table class="comparacion"><thead><tr><th>#</th><th>obtuviste</th><th>esperaba</th></tr></thead><tbody>${filas.join("")}</tbody></table>`;
}

function comparacionMatriz(obtenido, esperado) {
  const dimObt = dimension(obtenido);
  const dimEsp = dimension(esperado);
  const nota = dimObt !== dimEsp ? `<div class="nota-tipo">Tamaño distinto: obtuviste ${dimObt}, se esperaba ${dimEsp}.</div>` : "";
  return `${nota}<div class="grillas">
    <div><div class="etq">obtuviste</div>${grilla(obtenido, esperado)}</div>
    <div><div class="etq">esperaba</div>${grilla(esperado, obtenido)}</div></div>`;
}

function comparacionHtml(comp) {
  const { obtenido, esperado, op } = comp;
  if (op !== "==") {
    return `<div class="par"><span class="etq">obtuviste</span>${valorHtml(obtenido)}</div>
      <div class="par"><span class="etq">se esperaba que fuera ${esc(op)}</span>${valorHtml(esperado)}</div>`;
  }
  const tipos = notaTipos(obtenido, esperado);
  if (tipos || ESCALARES.has(obtenido.t)) {
    return `${tipos}<div class="par"><span class="etq">obtuviste</span>${valorHtml(obtenido)}</div>
      <div class="par"><span class="etq">esperaba</span>${valorHtml(esperado)}</div>`;
  }
  if (obtenido.t === "dict") return comparacionDict(obtenido, esperado);
  if (esMatriz(obtenido) && esMatriz(esperado) && obtenido.v.length <= 30 && esperado.v.length <= 30) return comparacionMatriz(obtenido, esperado);
  if (obtenido.t === "list" || obtenido.t === "tuple") return comparacionLista(obtenido, esperado);
  return `<div class="par"><span class="etq">obtuviste</span>${valorHtml(obtenido)}</div>
    <div class="par"><span class="etq">esperaba</span>${valorHtml(esperado)}</div>`;
}

function mensajeExcepcion(detalle, tipo) {
  const lineas = (detalle || "").split("\n").filter((l) => l.startsWith("E "));
  const encontrada = lineas.find((l) => l.includes(tipo));
  return (encontrada || lineas[lineas.length - 1] || "").replace(/^E\s+/, "");
}

function detalleAmigable(t, lineaCodigo) {
  const partes = [];
  const condicion = !t.comparacion && t.tipo_error === "AssertionError" && t.llamada?.startsWith("assert ");
  if (t.llamada) {
    const etiqueta = condicion ? "falló" : "probando";
    partes.push(`<div class="par"><span class="etq">${etiqueta}</span><code class="valor">${esc(t.llamada)}</code></div>`);
  }
  const variables = Object.entries(t.variables || {});
  if (variables.length) {
    partes.push(`<div class="variables">${variables.map(([nombre, v]) =>
      `<div class="par"><span class="etq">${esc(nombre)} =</span>${valorHtml(v)}</div>`).join("")}</div>`);
  }
  if (t.comparacion) {
    partes.push(comparacionHtml(t.comparacion));
  } else if (t.tipo_error && t.tipo_error !== "AssertionError") {
    partes.push(`<div class="excepcion">Tu código lanzó <strong>${esc(mensajeExcepcion(t.detalle, t.tipo_error) || t.tipo_error)}</strong>
      ${t.linea ? `en la línea ${t.linea}:` : ""}</div>`);
    if (lineaCodigo) partes.push(`<pre class="linea-codigo"><span class="num-linea">${t.linea}</span>${esc(lineaCodigo)}</pre>`);
  } else if (condicion) {
    partes.push('<div class="nota-tipo">Esa condición del test resultó falsa con los valores de arriba.</div>');
  } else {
    return "";
  }
  return `<div class="amigable solo-practica">${partes.join("")}</div>`;
}
