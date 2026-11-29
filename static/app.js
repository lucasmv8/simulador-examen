const $ = (sel) => document.querySelector(sel);
const DURACION_EXAMEN = 60 * 60;
const ETIQUETA_ESTADO = { no_empezado: "No empezado", en_progreso: "En progreso", resuelto: "Resuelto" };

const estado = {
  ejercicio: null,
  editor: null,
  docs: {},
  archivoActual: null,
  temporizadorGuardado: null,
  lineasMarcadas: [],
  sintaxisCargada: false,
  entregando: false,
  vistaLog: null,
};

function escapar(texto) {
  return String(texto ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

async function api(url, cuerpo) {
  const opciones = cuerpo === undefined ? {} : {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(cuerpo),
  };
  const r = await fetch(url, opciones);
  if (!r.ok) throw new Error(`Error ${r.status} en ${url}`);
  return r.json();
}

function leerLocal(clave) {
  try { return localStorage.getItem(clave); } catch { return null; }
}

function escribirLocal(clave, valor) {
  try {
    if (valor === null) localStorage.removeItem(clave);
    else localStorage.setItem(clave, valor);
  } catch { }
}

function mostrarVista(nombre) {
  for (const v of ["catalogo", "sintaxis", "ejercicio"]) {
    $(`#vista-${v}`).classList.toggle("oculto", v !== nombre);
  }
  document.querySelectorAll("[data-nav]").forEach((a) => {
    a.classList.toggle("activo", a.dataset.nav === nombre || (nombre === "ejercicio" && a.dataset.nav === "catalogo"));
  });
}

async function router() {
  const hash = location.hash || "#/";
  if (hash.startsWith("#/ej/")) {
    mostrarVista("ejercicio");
    await abrirEjercicio(decodeURIComponent(hash.slice(5)));
  } else if (hash === "#/sintaxis") {
    mostrarVista("sintaxis");
    await cargarSintaxis();
  } else {
    mostrarVista("catalogo");
    await cargarCatalogo();
  }
  actualizarReloj();
}

async function cargarCatalogo() {
  const lista = await api("/api/ejercicios");
  const tarjeta = (e) => `
    <a class="tarjeta" href="#/ej/${encodeURIComponent(e.id)}">
      <h3>${escapar(e.titulo)}</h3>
      <div class="tema">${escapar(e.tema)}</div>
      <div class="fila">
        <span class="badge ${escapar(e.dificultad)}">${escapar(e.dificultad)}</span>
        <span class="badge ${escapar(e.estado)}">${ETIQUETA_ESTADO[e.estado] || e.estado}</span>
        <span class="badge">${e.total_tests} tests</span>
        ${e.mejor_nota ? `<span class="badge">mejor nota ${e.mejor_nota.toFixed(1)} (${escapar(e.mejor_aprobados)})</span>` : ""}
        ${e.ultima_entrega ? `<span class="badge entrega ${e.ultima_entrega.nota >= 4 ? "aprueba" : "reprueba"}">examen ${e.ultima_entrega.nota.toFixed(1)} · ${formatoMinutos(e.ultima_entrega.segundos)}</span>` : ""}
      </div>
    </a>`;
  const seccion = (parte, titulo, sub) => {
    const items = lista.filter((e) => e.parte === parte);
    const resueltos = items.filter((e) => e.estado === "resuelto").length;
    return `
      <h2>${titulo}</h2>
      <p class="sub">${sub} · ${resueltos}/${items.length} resueltos</p>
      <div class="tarjetas">${items.map(tarjeta).join("")}</div>`;
  };
  $("#vista-catalogo").innerHTML = `
    <div class="catalogo">
      ${seccion(2, "Parte 2: arreglar código", "Código con 2 a 4 errores de lógica. Encuéntralos sin cambiar lo que funciona")}
      ${seccion(3, "Parte 3: implementar", "Pipelines sobre CSV/JSON con funciones encadenadas y contrato exacto")}
    </div>`;
}

function borrarIndentacion(cm) {
  if (cm.somethingSelected() || cm.listSelections().length > 1) return CodeMirror.Pass;
  const cursor = cm.getCursor();
  const antes = cm.getLine(cursor.line).slice(0, cursor.ch);
  if (!antes.length || /[^ ]/.test(antes)) return CodeMirror.Pass;
  const unidad = cm.getOption("indentUnit");
  const borrar = antes.length % unidad || unidad;
  cm.replaceRange("", { line: cursor.line, ch: cursor.ch - borrar }, cursor, "+delete");
}

function crearEditor() {
  if (estado.editor) return;
  estado.editor = CodeMirror($("#editor"), {
    lineNumbers: true,
    theme: "material-darker",
    indentUnit: 4,
    tabSize: 4,
    indentWithTabs: false,
    matchBrackets: true,
    styleActiveLine: true,
    autoCloseBrackets: { pairs: "()[]{}''\"\"", explode: "()[]{}" },
    keyMap: "sublime",
    foldGutter: true,
    foldOptions: { rangeFinder: CodeMirror.fold.indent, widget: "…" },
    gutters: ["CodeMirror-linenumbers", "CodeMirror-foldgutter"],
    extraKeys: {
      Tab: (cm) => cm.somethingSelected() ? cm.indentSelection("add") : cm.replaceSelection("    ", "end"),
      "Shift-Tab": (cm) => cm.indentSelection("subtract"),
      Backspace: borrarIndentacion,
      "Alt-Up": "swapLineUp",
      "Alt-Down": "swapLineDown",
      "Shift-Cmd-K": "deleteLine",
      "Shift-Ctrl-K": "deleteLine",
      "Cmd-/": "toggleComment",
      "Ctrl-/": "toggleComment",
      "Ctrl-Space": (cm) => cm.showHint({ hint: CodeMirror.hint.anyword, completeSingle: false }),
      "Cmd-Left": "goLineStartSmart",
      Home: "goLineStartSmart",
      "Ctrl-Enter": () => correrTests(),
      "Cmd-Enter": () => correrTests(),
    },
  });
  estado.editor.addOverlay({
    token(stream) {
      const enIndentacion = /^ *$/.test(stream.string.slice(0, stream.pos));
      if (enIndentacion && stream.match("    ")) return "guia";
      stream.skipToEnd();
      return null;
    },
  });
}

async function abrirEjercicio(id) {
  crearEditor();
  const datos = await api(`/api/ejercicios/${encodeURIComponent(id)}`);
  estado.ejercicio = datos;
  estado.docs = {};
  estado.vistaLog = null;
  const archivoAlumno = datos.meta.archivo_alumno;
  const docAlumno = CodeMirror.Doc(datos.codigo, "python");
  docAlumno.on("change", () => programarGuardado());
  estado.docs[archivoAlumno] = docAlumno;

  $("#ej-titulo").textContent = datos.meta.titulo;
  $("#ej-badges").innerHTML = `<span class="badge ${escapar(datos.meta.dificultad)}">${escapar(datos.meta.dificultad)}</span>
    <span class="badge">Parte ${datos.meta.parte}</span>`;
  $("#ej-enunciado").innerHTML = marked.parse(datos.enunciado);

  const archivos = [archivoAlumno, ...datos.archivos_datos];
  $("#arbol-archivos").innerHTML = archivos.map((a) => `
    <li data-archivo="${escapar(a)}" title="${escapar(a)}">${a === archivoAlumno ? "🐍" : "📄"} ${escapar(a)}
      ${a === archivoAlumno ? "" : '<span class="candado">🔒</span>'}</li>`).join("");
  document.querySelectorAll("#arbol-archivos li").forEach((li) => {
    li.addEventListener("click", () => seleccionarArchivo(li.dataset.archivo));
  });

  renderPistas(datos.pistas_vistas, datos.pistas_totales);
  $("#resultado").innerHTML = datos.entregado
    ? '<div class="vacio">Ejercicio entregado. Desbloquéalo para volver a correr tests.</div>'
    : '<div class="vacio">Corre los tests para ver el log.</div>';
  $("#estado-guardado").textContent = datos.entregado ? "entregado" : datos.estado === "resuelto" ? "✔ resuelto" : "";
  await seleccionarArchivo(archivoAlumno);
  aplicarBloqueo();
  setTimeout(() => estado.editor.refresh(), 0);
}

async function seleccionarArchivo(nombre) {
  const ej = estado.ejercicio;
  if (!estado.docs[nombre]) {
    const r = await api(`/api/ejercicios/${encodeURIComponent(ej.meta.id)}/archivo/${encodeURIComponent(nombre)}`);
    const modo = nombre.endsWith(".json") ? { name: "javascript", json: true } : null;
    estado.docs[nombre] = CodeMirror.Doc(r.contenido, modo);
  }
  estado.archivoActual = nombre;
  estado.editor.swapDoc(estado.docs[nombre]);
  const esAlumno = nombre === ej.meta.archivo_alumno;
  const editable = esAlumno && !ej.entregado;
  estado.editor.setOption("readOnly", editable ? false : "nocursor");
  $("#archivo-actual").textContent = editable ? nombre : `${nombre} (solo lectura)`;
  document.querySelectorAll("#arbol-archivos li").forEach((li) => li.classList.toggle("activo", li.dataset.archivo === nombre));
  estado.editor.focus();
}

function docAlumno() {
  return estado.docs[estado.ejercicio.meta.archivo_alumno];
}

function programarGuardado() {
  if (estado.ejercicio?.entregado) return;
  $("#estado-guardado").textContent = "guardando…";
  clearTimeout(estado.temporizadorGuardado);
  estado.temporizadorGuardado = setTimeout(guardarCodigo, 800);
}

async function guardarCodigo() {
  const ej = estado.ejercicio;
  if (!ej) return;
  await api(`/api/ejercicios/${encodeURIComponent(ej.meta.id)}/codigo`, { codigo: docAlumno().getValue() });
  $("#estado-guardado").textContent = "guardado";
}

function limpiarMarcas() {
  const doc = docAlumno();
  for (const n of estado.lineasMarcadas) doc.removeLineClass(n, "background", "cm-linea-error");
  estado.lineasMarcadas = [];
}

function marcarLinea(linea) {
  if (!linea) return;
  const n = linea - 1;
  if (n < 0 || n >= docAlumno().lineCount() || estado.lineasMarcadas.includes(n)) return;
  docAlumno().addLineClass(n, "background", "cm-linea-error");
  estado.lineasMarcadas.push(n);
}

async function correrTests() {
  const ej = estado.ejercicio;
  if (!ej || ej.entregado) return;
  const boton = $("#btn-correr");
  boton.disabled = true;
  boton.textContent = "Corriendo…";
  recordarVistaLog();
  $("#resultado").innerHTML = '<div class="vacio">Ejecutando pytest (máximo 30 segundos)…</div>';
  try {
    clearTimeout(estado.temporizadorGuardado);
    const r = await api(`/api/ejercicios/${encodeURIComponent(ej.meta.id)}/correr`, { codigo: docAlumno().getValue() });
    renderResultado(r);
    $("#estado-guardado").textContent = r.estado === "resuelto" ? "✔ resuelto" : "guardado";
  } catch (e) {
    $("#resultado").innerHTML = `<div class="aviso error">${escapar(e.message)}</div>`;
  } finally {
    boton.disabled = false;
    boton.textContent = "▶ Correr tests";
  }
}

function partesNombreTest(nombre) {
  const m = nombre.match(/^test_(\d+)_(.+?)__(.+)$/);
  if (!m) return { numero: "", funcion: "otros", descripcion: nombre.replace(/^test_/, "").replaceAll("_", " ") };
  return { numero: m[1], funcion: m[2], descripcion: m[3].replaceAll("_", " ") };
}

function renderTest(t, abierto) {
  const paso = t.estado === "passed";
  marcarLinea(paso ? null : t.linea);
  const { numero, descripcion } = partesNombreTest(t.nombre);
  const cuerpo = [];
  if (!paso) {
    const lineaCodigo = t.linea && t.linea <= docAlumno().lineCount() ? docAlumno().getLine(t.linea - 1) : "";
    const amigable = detalleAmigable(t, lineaCodigo);
    const crudo = `<pre class="log">${escapar(t.detalle || t.mensaje)}</pre>`;
    if (amigable) {
      cuerpo.push(amigable);
      cuerpo.push(`<details class="pytest-crudo solo-practica"><summary>Ver salida de pytest</summary>${crudo}</details>`);
      cuerpo.push(`<div class="solo-examen">${crudo}</div>`);
    } else {
      cuerpo.push(crudo);
    }
    if (t.pistas.length) cuerpo.push(`<div class="solo-practica">${t.pistas.map((p) => `<div class="aviso pista-error">💡 ${escapar(p)}</div>`).join("")}</div>`);
  }
  if (t.salida) cuerpo.push(`<div class="etiqueta-salida">Salida (print)</div><pre class="log">${escapar(t.salida)}</pre>`);
  const meta = [
    t.tipo_error ? `<span class="tipo">${escapar(t.tipo_error)}</span>` : "",
    t.linea ? `<span>línea ${t.linea}</span>` : "",
  ].join("");
  return `
    <details class="test ${t.estado}" data-nombre="${escapar(t.nombre)}" ${abierto ? "open" : ""}>
      <summary title="${escapar(t.nombre)}">
        <span class="icono">${paso ? "✓" : "✗"}</span>
        <span class="num">${numero}</span>
        <span class="desc">${escapar(descripcion)}</span>
        ${meta ? `<span class="meta">${meta}</span>` : ""}
      </summary>
      ${cuerpo.length ? `<div class="cuerpo">${cuerpo.join("")}</div>` : ""}
    </details>`;
}

function recordarVistaLog() {
  const contenedor = $("#resultado");
  if (!contenedor.querySelector("details.test")) return;
  estado.vistaLog = {
    abiertos: new Set([...contenedor.querySelectorAll("details.test[open]")].map((d) => d.dataset.nombre)),
    logCompleto: Boolean(contenedor.querySelector("details.log-completo[open]")),
    scroll: contenedor.scrollTop,
  };
}

function renderResultado(r) {
  limpiarMarcas();
  const partes = [];
  const aprueba = r.nota >= 4.0;
  partes.push(`
    <div class="marcador">
      <span class="casos">${r.aprobados}/${r.total}</span>
      <span class="nota ${aprueba ? "aprueba" : "reprueba"}">Nota ${r.nota.toFixed(1)}</span>
      <span class="tenue python">Python ${escapar(r.python)}</span>
    </div>
    <div class="barra-progreso"><div style="width:${r.total ? (r.aprobados / r.total) * 100 : 0}%"></div></div>`);
  if (r.tiempo_agotado) {
    partes.push('<div class="aviso error">Tiempo agotado (30 s). ¿Hay un while que nunca termina?</div>');
  }
  if (r.error_importacion && !r.tiempo_agotado) {
    marcarLinea(r.linea_importacion);
    partes.push(`<div class="aviso error"><strong>El archivo no se pudo importar.</strong> Fallan todos los tests, como en el examen.
      ${r.linea_importacion ? `Mira la línea ${r.linea_importacion}.` : ""} Revisa el log completo abajo.</div>`);
  }
  if (r.pistas_generales.length) {
    partes.push(`<div class="solo-practica">${r.pistas_generales.map((p) => `<div class="aviso pista-error">💡 ${escapar(p)}</div>`).join("")}</div>`);
  }
  const primerFallo = r.tests.find((t) => t.estado !== "passed");
  const vista = estado.vistaLog;
  const grupos = new Map();
  for (const t of r.tests) {
    const { funcion } = partesNombreTest(t.nombre);
    if (!grupos.has(funcion)) grupos.set(funcion, []);
    grupos.get(funcion).push(t);
  }
  for (const [funcion, tests] of grupos) {
    if (!tests.length) continue;
    const aprobados = tests.filter((t) => t.estado === "passed").length;
    const completa = aprobados === tests.length;
    partes.push(`
      <section class="grupo-funcion">
        <div class="grupo-cab ${completa ? "ok" : "mal"}">
          <span class="grupo-nombre">${escapar(funcion)}</span>
          <span class="grupo-cuenta">${aprobados}/${tests.length}</span>
        </div>
        ${tests.map((t) => renderTest(t, vista ? vista.abiertos.has(t.nombre) : t === primerFallo)).join("")}
      </section>`);
  }
  const logAbierto = r.error_importacion || Boolean(vista?.logCompleto);
  partes.push(`<details class="log-completo" ${logAbierto ? "open" : ""}><summary>Log completo de pytest</summary><pre class="log">${escapar(r.log)}</pre></details>`);
  $("#resultado").innerHTML = partes.join("");
  if (vista) $("#resultado").scrollTop = vista.scroll;
}

function renderPistas(vistas, total) {
  $("#lista-pistas").innerHTML = vistas.map((p) => `<li>${escapar(p)}</li>`).join("");
  const boton = $("#btn-pista");
  if (vistas.length >= total) {
    boton.textContent = "Ya viste las 3 pistas";
    boton.disabled = true;
  } else {
    boton.textContent = `Ver pista ${vistas.length + 1} de ${total}`;
    boton.disabled = false;
  }
}

async function pedirPista() {
  const ej = estado.ejercicio;
  const r = await api(`/api/ejercicios/${encodeURIComponent(ej.meta.id)}/pista`, {});
  renderPistas(r.pistas_vistas, ej.pistas_totales);
}

async function verSolucion() {
  const ej = estado.ejercicio;
  const ok = confirm("¿Seguro que quieres ver la solución completa?\n\nAntes intenta: trazar a mano un ejemplo, leer el tipo de error y la línea, y pedir las pistas.");
  if (!ok) return;
  const r = await api(`/api/ejercicios/${encodeURIComponent(ej.meta.id)}/solucion`, { confirmo: true });
  $("#modal-titulo").textContent = "Solución de referencia";
  const cuerpo = $("#modal-cuerpo");
  cuerpo.innerHTML = r.bugs.length
    ? `<p><strong>Errores que tenía el código base:</strong></p><ol>${r.bugs.map((b) => `<li>${escapar(b)}</li>`).join("")}</ol>`
    : "";
  const contenedor = document.createElement("div");
  cuerpo.appendChild(contenedor);
  $("#modal").classList.remove("oculto");
  CodeMirror(contenedor, { value: r.codigo, mode: "python", theme: "material-darker", readOnly: true, lineNumbers: true });
}

async function reiniciarCodigo() {
  if (!confirm("¿Reiniciar el código al estado inicial? Perderás tus cambios en este ejercicio.")) return;
  const ej = estado.ejercicio;
  const r = await api(`/api/ejercicios/${encodeURIComponent(ej.meta.id)}/reiniciar`, {});
  limpiarMarcas();
  docAlumno().setValue(r.codigo);
  await seleccionarArchivo(ej.meta.archivo_alumno);
}

function examenActivo() {
  const inicio = Number(leerLocal("examen_inicio"));
  const ejercicio = leerLocal("examen_ejercicio");
  return inicio > 0 && ejercicio ? { inicio, ejercicio } : null;
}

function terminarExamenLocal() {
  escribirLocal("examen_inicio", null);
  escribirLocal("examen_ejercicio", null);
}

function segundosUsados(examen) {
  return Math.min(DURACION_EXAMEN, Math.floor((Date.now() - examen.inicio) / 1000));
}

function formatoMinutos(segundos) {
  return `${String(Math.floor(segundos / 60)).padStart(2, "0")}:${String(segundos % 60).padStart(2, "0")}`;
}

function enEjercicioDelExamen(examen) {
  return Boolean(examen && estado.ejercicio && estado.ejercicio.meta.id === examen.ejercicio
    && location.hash.startsWith("#/ej/"));
}

function actualizarReloj() {
  const examen = examenActivo();
  const reloj = $("#reloj");
  const botonExamen = $("#btn-examen");
  const enEjercicio = location.hash.startsWith("#/ej/") && estado.ejercicio;
  document.body.classList.toggle("examen", Boolean(examen));
  reloj.classList.toggle("oculto", !examen);
  $("#btn-entregar").classList.toggle("oculto", !enEjercicioDelExamen(examen));
  if (examen) {
    botonExamen.textContent = "Abandonar examen";
    botonExamen.disabled = false;
    botonExamen.title = "Termina el examen sin entregar";
  } else {
    botonExamen.textContent = "Iniciar modo examen";
    botonExamen.disabled = !enEjercicio;
    botonExamen.title = enEjercicio ? "60 minutos con este ejercicio" : "Abre un ejercicio para iniciar el examen con él";
  }
  if (!examen) return;
  reloj.href = `#/ej/${encodeURIComponent(examen.ejercicio)}`;
  const restante = DURACION_EXAMEN - segundosUsados(examen);
  reloj.textContent = formatoMinutos(restante);
  reloj.classList.toggle("urgente", restante <= 300);
  if (restante <= 0) entregarExamen(true);
}

async function alternarExamen() {
  const examen = examenActivo();
  if (examen) {
    if (!confirm("¿Abandonar el examen sin entregar? No queda registrada ninguna nota.")) return;
    terminarExamenLocal();
    actualizarReloj();
    return;
  }
  const ej = estado.ejercicio;
  if (!ej || !location.hash.startsWith("#/ej/")) return;
  const ok = confirm(`Examen de 60 minutos con «${ej.meta.titulo}».\n\n`
    + "• Tu código vuelve al inicial.\n• Se ocultan las pistas y la solución.\n"
    + "• Al entregar, o cuando se acabe el tiempo, se corre la nota con tu código y el editor se bloquea.\n\n¿Comenzar?");
  if (!ok) return;
  const r = await api(`/api/ejercicios/${encodeURIComponent(ej.meta.id)}/iniciar_examen`, {});
  ej.entregado = false;
  estado.vistaLog = null;
  limpiarMarcas();
  docAlumno().setValue(r.codigo);
  $("#resultado").innerHTML = '<div class="vacio">Corre los tests para ver el log.</div>';
  aplicarBloqueo();
  await seleccionarArchivo(ej.meta.archivo_alumno);
  escribirLocal("examen_inicio", String(Date.now()));
  escribirLocal("examen_ejercicio", ej.meta.id);
  actualizarReloj();
}

async function entregarExamen(automatica) {
  const examen = examenActivo();
  if (!examen || estado.entregando) return;
  if (!automatica && !confirm("¿Entregar el examen? Se corre la nota con tu código actual y ya no podrás editarlo.")) return;
  estado.entregando = true;
  const enEjercicio = enEjercicioDelExamen(examen);
  const cuerpo = { segundos: segundosUsados(examen), automatica };
  if (enEjercicio) {
    clearTimeout(estado.temporizadorGuardado);
    cuerpo.codigo = docAlumno().getValue();
    recordarVistaLog();
    $("#resultado").innerHTML = '<div class="vacio">Entregando: corriendo los tests…</div>';
  }
  try {
    const r = await api(`/api/ejercicios/${encodeURIComponent(examen.ejercicio)}/entregar`, cuerpo);
    terminarExamenLocal();
    actualizarReloj();
    if (enEjercicioDelExamen({ ejercicio: examen.ejercicio })) {
      estado.ejercicio.entregado = true;
      estado.ejercicio.ultima_entrega = r.entrega;
      $("#estado-guardado").textContent = "entregado";
      renderResultado(r);
      aplicarBloqueo();
    }
    mostrarEntrega(r, examen.ejercicio);
  } catch (e) {
    if (e.message.startsWith("Error 409")) {
      terminarExamenLocal();
      actualizarReloj();
    } else if (!automatica) {
      alert(`No se pudo entregar: ${e.message}. Intenta de nuevo con «Entregar examen».`);
    }
  } finally {
    estado.entregando = false;
  }
}

function mostrarEntrega(r, ejercicioId) {
  const e = r.entrega;
  const aprueba = e.nota >= 4.0;
  const funciones = Object.entries(r.resumen_funciones).filter(([, v]) => v.total > 0);
  $("#modal-titulo").textContent = "Examen entregado";
  $("#modal-cuerpo").innerHTML = `
    <div class="entrega-final">
      <div class="entrega-nota ${aprueba ? "aprueba" : "reprueba"}">${e.nota.toFixed(1)}</div>
      <div class="entrega-datos">
        <div><strong>${e.aprobados}/${e.total}</strong> tests aprobados</div>
        <div>Tiempo usado: <strong>${formatoMinutos(e.segundos)}</strong> de 60:00</div>
        ${e.automatica ? '<div class="tenue">Entrega automática: se acabó el tiempo.</div>' : ""}
        <div class="tenue">${aprueba ? "Aprobado (nota ≥ 4.0)" : "Reprobado (nota < 4.0)"}</div>
      </div>
    </div>
    ${funciones.length ? `<table class="entrega-funciones">${funciones.map(([f, v]) =>
      `<tr><td>${v.aprobados === v.total ? "✓" : "✗"} ${escapar(f)}</td><td>${v.aprobados}/${v.total}</td></tr>`).join("")}</table>` : ""}
    <p class="tenue">El detalle de cada test quedó en el panel de resultados. El editor quedó bloqueado; para seguir practicando usa «Desbloquear» en el ejercicio.</p>
    ${location.hash === `#/ej/${encodeURIComponent(ejercicioId)}` ? "" : `<a class="btn btn-sec" href="#/ej/${encodeURIComponent(ejercicioId)}">Ir al ejercicio</a>`}`;
  $("#modal").classList.remove("oculto");
}

function aplicarBloqueo() {
  const ej = estado.ejercicio;
  const bloqueado = Boolean(ej && ej.entregado);
  $("#btn-correr").disabled = bloqueado;
  $("#btn-reiniciar").disabled = bloqueado;
  const banner = $("#banner-entrega");
  banner.classList.toggle("oculto", !bloqueado);
  if (bloqueado) {
    const e = ej.ultima_entrega;
    banner.innerHTML = `
      <span>🔒 Entregado${e ? ` · nota <strong>${e.nota.toFixed(1)}</strong> · ${formatoMinutos(e.segundos)} usados` : ""}</span>
      <button id="btn-desbloquear" class="btn btn-sec">Desbloquear</button>`;
    $("#btn-desbloquear").addEventListener("click", desbloquear);
  }
  if (estado.archivoActual === ej?.meta.archivo_alumno) {
    estado.editor.setOption("readOnly", bloqueado ? "nocursor" : false);
  }
}

async function desbloquear() {
  const ej = estado.ejercicio;
  await api(`/api/ejercicios/${encodeURIComponent(ej.meta.id)}/reabrir`, {});
  ej.entregado = false;
  $("#estado-guardado").textContent = "";
  if ($("#resultado .vacio")) $("#resultado").innerHTML = '<div class="vacio">Corre los tests para ver el log.</div>';
  aplicarBloqueo();
}

function normalizar(texto) {
  return texto.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
}

async function cargarSintaxis() {
  if (estado.sintaxisCargada) return;
  const r = await api("/api/sintaxis");
  const secciones = [];
  let actual = null;
  let bloque = null;
  for (const linea of r.contenido.split("\n")) {
    if (linea.startsWith("## ")) {
      actual = { titulo: linea.slice(3), bloques: [] };
      secciones.push(actual);
      bloque = null;
    } else if (linea.startsWith("### ")) {
      bloque = { titulo: linea.slice(4), lineas: [] };
      actual.bloques.push(bloque);
    } else if (bloque) {
      bloque.lineas.push(linea);
    }
  }
  $("#sintaxis-contenido").innerHTML = secciones.map((s) => `
    <section class="seccion-sintaxis">
      <h2>${escapar(s.titulo)}</h2>
      ${s.bloques.map((b) => `<div class="bloque"><h3>${escapar(b.titulo)}</h3>${marked.parse(b.lineas.join("\n"))}</div>`).join("")}
    </section>`).join("");
  document.querySelectorAll(".bloque").forEach((b) => { b.dataset.original = b.innerHTML; b.dataset.texto = normalizar(b.textContent); });
  estado.sintaxisCargada = true;
}

function resaltar(nodo, consulta) {
  const caminante = document.createTreeWalker(nodo, NodeFilter.SHOW_TEXT);
  const textos = [];
  while (caminante.nextNode()) textos.push(caminante.currentNode);
  for (const t of textos) {
    const norm = normalizar(t.nodeValue);
    const i = norm.indexOf(consulta);
    if (i < 0) continue;
    const marca = document.createElement("mark");
    const medio = t.splitText(i);
    medio.splitText(consulta.length);
    marca.textContent = medio.nodeValue;
    medio.replaceWith(marca);
  }
}

function filtrarSintaxis() {
  const consulta = normalizar($("#buscar-sintaxis").value.trim());
  document.querySelectorAll(".bloque").forEach((b) => {
    b.innerHTML = b.dataset.original;
    const coincide = !consulta || b.dataset.texto.includes(consulta);
    b.classList.toggle("oculto", !coincide);
    if (consulta && coincide) resaltar(b, consulta);
  });
  document.querySelectorAll(".seccion-sintaxis").forEach((s) => {
    s.classList.toggle("oculto", !s.querySelector(".bloque:not(.oculto)"));
  });
}

$("#btn-correr").addEventListener("click", correrTests);
$("#btn-pista").addEventListener("click", pedirPista);
$("#btn-solucion").addEventListener("click", verSolucion);
$("#btn-reiniciar").addEventListener("click", reiniciarCodigo);
$("#btn-examen").addEventListener("click", alternarExamen);
$("#btn-entregar").addEventListener("click", () => entregarExamen(false));
$("#modal-cerrar").addEventListener("click", () => $("#modal").classList.add("oculto"));
$("#buscar-sintaxis").addEventListener("input", filtrarSintaxis);
const ANCHO_MIN_LATERAL = 200;
const ANCHO_MIN_CENTRO = 240;
const ANCHO_DIVISORES = 10;

function aplicarAncho(lado, px) {
  $("#vista-ejercicio").style.setProperty(`--col-${lado}`, `${px}px`);
}

function iniciarArrastre(evento) {
  const divisor = evento.currentTarget;
  const lado = divisor.dataset.divisor;
  const vista = $("#vista-ejercicio");
  const caja = vista.getBoundingClientRect();
  const otro = lado === "izq" ? $(".panel-log") : $(".panel-enunciado");
  const anchoOtro = otro.getBoundingClientRect().width;
  const maximo = caja.width - anchoOtro - ANCHO_MIN_CENTRO - ANCHO_DIVISORES;
  let ancho = null;

  evento.preventDefault();
  divisor.classList.add("arrastrando");
  document.body.classList.add("redimensionando");

  const mover = (e) => {
    const bruto = lado === "izq" ? e.clientX - caja.left : caja.right - e.clientX;
    ancho = Math.round(Math.max(ANCHO_MIN_LATERAL, Math.min(maximo, bruto)));
    aplicarAncho(lado, ancho);
    if (estado.editor) estado.editor.refresh();
  };
  const soltar = () => {
    divisor.classList.remove("arrastrando");
    document.body.classList.remove("redimensionando");
    window.removeEventListener("pointermove", mover);
    window.removeEventListener("pointerup", soltar);
    if (ancho !== null) escribirLocal(`ancho_${lado}`, String(ancho));
  };
  window.addEventListener("pointermove", mover);
  window.addEventListener("pointerup", soltar);
}

["izq", "der"].forEach((lado) => {
  const guardado = Number(leerLocal(`ancho_${lado}`));
  if (guardado >= ANCHO_MIN_LATERAL) aplicarAncho(lado, guardado);
});
document.querySelectorAll(".divisor").forEach((d) => {
  d.addEventListener("pointerdown", iniciarArrastre);
  d.addEventListener("dblclick", () => {
    $("#vista-ejercicio").style.removeProperty(`--col-${d.dataset.divisor}`);
    escribirLocal(`ancho_${d.dataset.divisor}`, null);
    if (estado.editor) estado.editor.refresh();
  });
});
window.addEventListener("hashchange", router);
setInterval(actualizarReloj, 1000);
actualizarReloj();
router();
