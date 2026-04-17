/* =========================================================
   Calculadora Hipotecaria España – Frontend Logic
   ========================================================= */

"use strict";

let ultimoResultado = null;
let ultimosParams   = null;

// ── Helpers de formato ────────────────────────────────────
const fmtEur = v =>
  new Intl.NumberFormat("es-ES", { style: "currency", currency: "EUR", maximumFractionDigits: 0 }).format(v);

const fmtPct = v =>
  (v * 100).toLocaleString("es-ES", { minimumFractionDigits: 1, maximumFractionDigits: 2 }) + " %";

const fmtNum = (v, dec = 0) =>
  v.toLocaleString("es-ES", { minimumFractionDigits: dec, maximumFractionDigits: dec });

// ── Cargar CCAA ───────────────────────────────────────────
async function cargarCCAA() {
  try {
    const res  = await fetch("/api/ccaa");
    const list = await res.json();
    const sel  = document.getElementById("ccaa");
    sel.innerHTML = list
      .map(c => `<option value="${c.id}">${c.nombre}</option>`)
      .join("");
    // Default: Madrid
    const madrid = list.find(c => c.id === "madrid");
    if (madrid) sel.value = "madrid";
  } catch (e) {
    console.error("Error cargando CCAA:", e);
  }
}

// ── Recoger parámetros del formulario ────────────────────
function getParams() {
  return {
    ccaa:              document.getElementById("ccaa").value,
    tipo_vivienda:     document.getElementById("tipo_vivienda").value,
    destino:           document.getElementById("destino").value,
    precio:            parseFloat(document.getElementById("precio").value),
    edad:              parseInt(document.getElementById("edad").value),
    aportacion:        parseFloat(document.getElementById("aportacion").value),
    residente:         document.getElementById("residente").checked,
    discapacidad:      document.getElementById("discapacidad").checked,
    familia_numerosa:  document.getElementById("familia_numerosa").checked,
    municipio_rural:   document.getElementById("municipio_rural").checked,
    int_anual:         parseFloat(document.getElementById("int_anual").value) / 100,
    com_apertura_pct:  parseFloat(document.getElementById("com_apertura_pct").value) / 100,
    seguros_pct:       parseFloat(document.getElementById("seguros_pct").value) / 100,
    notaria:           parseFloat(document.getElementById("notaria").value),
    registro:          parseFloat(document.getElementById("registro").value),
    tasacion:          parseFloat(document.getElementById("tasacion").value),
  };
}

// ── Cálculo principal ─────────────────────────────────────
async function calcular() {
  const btn = document.getElementById("btnCalcular");
  btn.disabled = true;
  btn.classList.add("loading");
  document.getElementById("alertas").innerHTML = "";

  const params = getParams();

  try {
    const res = await fetch("/api/calcular", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(params),
    });

    if (!res.ok) {
      const err = await res.json();
      mostrarAlerta(err.detail || "Error en el cálculo");
      return;
    }

    const data = await res.json();
    ultimoResultado = data;
    ultimosParams   = params;

    // Alertas del servidor
    if (data.alertas && data.alertas.length) {
      data.alertas.forEach(a => mostrarAlerta(a));
    }

    renderResultados(data, params);

    // Mostrar botones PDF
    document.getElementById("btnPdf").style.display = "flex";
    // Botón EN solo si no residente
    document.getElementById("btnPdfEn").style.display =
      params.residente ? "none" : "flex";
    // Ocultar historial si estaba abierto
    document.getElementById("card-historial").style.display = "none";

  } catch (e) {
    mostrarAlerta("Error de red: " + e.message);
  } finally {
    btn.disabled = false;
    btn.classList.remove("loading");
  }
}

// ── Render resultados ─────────────────────────────────────
function renderResultados(d, params) {
  document.getElementById("placeholder").style.display = "none";

  const { resumen, impuestos, hipoteca, tabla_amortizacion } = d;

  // ── KPIs
  const kpis = [
    {
      label: "Precio vivienda",
      valor: fmtEur(resumen.precio),
      sub:   `Financiado ${fmtPct(hipoteca.pct_financiado / 100)}`,
      cls:   "",
    },
    {
      label: "Hipoteca necesaria",
      valor: fmtEur(resumen.hipoteca),
      sub:   `Plazo ${hipoteca.plazo} años`,
      cls:   "azul",
    },
    {
      label: "Cuota mensual",
      valor: fmtEur(resumen.cuota_mensual),
      sub:   `TIN ${fmtPct(hipoteca.int_anual)}`,
      cls:   "naranja",
    },
    {
      label: "Total gastos",
      valor: fmtEur(resumen.total_gastos),
      sub:   `${fmtPct(resumen.total_gastos / resumen.precio)} del precio`,
      cls:   "rojo",
    },
    {
      label: "Total necesario",
      valor: fmtEur(resumen.total_necesario),
      sub:   `Aportación ${fmtEur(resumen.aportacion)}`,
      cls:   "verde",
    },
    {
      label: impuestos.impuesto_nombre,
      valor: fmtEur(impuestos.impuesto_principal),
      sub:   fmtPct(impuestos.impuesto_tipo_pct),
      cls:   "",
    },
  ];

  const kpisEl = document.getElementById("kpis");
  kpisEl.innerHTML = kpis.map(k => `
    <div class="kpi ${k.cls}">
      <div class="kpi-label">${k.label}</div>
      <div class="kpi-valor">${k.valor}</div>
      <div class="kpi-sub">${k.sub}</div>
    </div>
  `).join("");
  kpisEl.style.display = "grid";

  // ── Desglose fiscal
  const ahorro = impuestos.ahorro_vs_general;
  const badgeEl = document.getElementById("bonif-badge");
  badgeEl.innerHTML = `
    <div class="bonif-badge">
      ✅ ${impuestos.bonificacion_aplicada}
      ${ahorro > 0 ? ` — ahorro: <strong>${fmtEur(ahorro)}</strong>` : ""}
    </div>
  `;

  const filas = [
    [`${impuestos.impuesto_nombre} <span class="tipo-badge">${fmtPct(impuestos.impuesto_tipo_pct)}</span>`,
      impuestos.impuesto_principal],
    impuestos.ajd > 0 ? [`AJD <span class="tipo-badge">${fmtPct(impuestos.ajd_tipo_pct)}</span>`,
      impuestos.ajd] : null,
    ["Notaría", params.notaria],
    ["Registro de la Propiedad", params.registro],
    ["Tasación", params.tasacion],
    ["Comisión apertura", hipoteca.com_apertura],
    ["Seguros vinculados", hipoteca.seguros],
  ].filter(Boolean);

  const totalGastos = filas.reduce((a, f) => a + f[1], 0);

  document.getElementById("tabla-fiscal").innerHTML = `
    <thead>
      <tr>
        <th>Concepto</th>
        <th style="text-align:right;">Importe</th>
      </tr>
    </thead>
    <tbody>
      ${filas.map(([c, v]) => `
        <tr>
          <td>${c}</td>
          <td class="monto">${fmtEur(v)}</td>
        </tr>`).join("")}
      ${ahorro > 0 ? `
        <tr class="ahorro">
          <td>💚 Ahorro por bonificación</td>
          <td class="monto">−${fmtEur(ahorro)}</td>
        </tr>` : ""}
    </tbody>
    <tfoot>
      <tr class="total">
        <td>TOTAL GASTOS</td>
        <td class="monto">${fmtEur(totalGastos)}</td>
      </tr>
    </tfoot>
  `;
  document.getElementById("card-fiscal").style.display = "block";

  // ── Financiación
  const pct = Math.min(100, hipoteca.pct_financiado);
  document.getElementById("info-hipoteca").innerHTML = `
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:14px;font-size:.85rem;">
      <div><strong>Importe hipoteca:</strong> ${fmtEur(resumen.hipoteca)}</div>
      <div><strong>Cuota mensual:</strong> ${fmtEur(resumen.cuota_mensual)}</div>
      <div><strong>Plazo:</strong> ${hipoteca.plazo} años</div>
      <div><strong>TIN:</strong> ${fmtPct(hipoteca.int_anual)}</div>
      <div><strong>Comisión apertura:</strong> ${fmtEur(hipoteca.com_apertura)} (${fmtPct(hipoteca.com_apertura_pct)})</div>
      <div><strong>Seguros:</strong> ${fmtEur(hipoteca.seguros)} (${fmtPct(hipoteca.seguros_pct)})</div>
    </div>
    <div style="font-size:.80rem;color:#6b7280;margin-bottom:4px;">
      Porcentaje financiado sobre precio: <strong>${fmtNum(hipoteca.pct_financiado, 1)} %</strong>
    </div>
    <div class="bar-wrap">
      <div class="bar-fill" style="width:${pct}%;">${pct > 12 ? fmtNum(hipoteca.pct_financiado, 1) + " %" : ""}</div>
    </div>
    <div style="display:flex;justify-content:space-between;font-size:.76rem;color:#9ca3af;margin-top:4px;">
      <span>0 %</span><span>Aportación personal ${fmtEur(resumen.aportacion)}</span><span>100 %</span>
    </div>
  `;
  document.getElementById("card-financiacion").style.display = "block";

  // ── Tabla amortización
  const head = `<thead><tr>
    <th>Año</th>
    <th>Cuota anual</th>
    <th>Capital amort.</th>
    <th>Intereses</th>
    <th>Capital pdte.</th>
  </tr></thead>`;

  const body = tabla_amortizacion.map(r => `
    <tr>
      <td>${r.anio}</td>
      <td>${fmtEur(r.cuota_anual)}</td>
      <td>${fmtEur(r.capital_amortizado)}</td>
      <td>${fmtEur(r.intereses)}</td>
      <td>${fmtEur(r.capital_pendiente)}</td>
    </tr>
  `).join("");

  const totCuota = tabla_amortizacion.reduce((a, r) => a + r.cuota_anual, 0);
  const totCap   = tabla_amortizacion.reduce((a, r) => a + r.capital_amortizado, 0);
  const totInt   = tabla_amortizacion.reduce((a, r) => a + r.intereses, 0);

  const foot = `<tfoot><tr>
    <td>Total</td>
    <td>${fmtEur(totCuota)}</td>
    <td>${fmtEur(totCap)}</td>
    <td>${fmtEur(totInt)}</td>
    <td>—</td>
  </tr></tfoot>`;

  document.getElementById("tabla-am").innerHTML = head + `<tbody>${body}</tbody>` + foot;
  document.getElementById("card-amortizacion").style.display = "block";

  // Scroll suave
  document.getElementById("kpis").scrollIntoView({ behavior: "smooth", block: "start" });
}

// ── Alertas ───────────────────────────────────────────────
function mostrarAlerta(msg) {
  const el = document.getElementById("alertas");
  el.innerHTML += `<div class="alerta">⚠️ <span>${msg}</span></div>`;
}

// ── Historial ─────────────────────────────────────────────
async function verHistorial() {
  const card = document.getElementById("card-historial");
  if (card.style.display === "block") {
    card.style.display = "none";
    return;
  }

  try {
    const res  = await fetch("/api/historial?limit=30");
    const list = await res.json();
    const el   = document.getElementById("hist-list");

    if (!list.length) {
      el.innerHTML = "<p style='color:#9ca3af;font-size:.82rem;padding:8px;'>No hay cálculos guardados.</p>";
    } else {
      el.innerHTML = list.map(h => `
        <div class="hist-item" onclick="cargarHistorial(${h.id})">
          <div>
            <strong>${h.ccaa.replace(/_/g, " ")}</strong> — ${fmtEur(h.precio)}
            <div class="hist-fecha">${h.tipo_vivienda.replace("_", " ")}</div>
          </div>
          <div class="hist-fecha">${h.fecha.split("T")[0]}</div>
        </div>
      `).join("");
    }

    document.getElementById("placeholder").style.display = "none";
    card.style.display = "block";
    card.scrollIntoView({ behavior: "smooth" });
  } catch (e) {
    mostrarAlerta("Error cargando historial: " + e.message);
  }
}

async function cargarHistorial(id) {
  try {
    const res  = await fetch(`/api/historial/${id}`);
    const data = await res.json();

    // Rellenar formulario con params guardados
    const p = data.params;
    document.getElementById("ccaa").value           = p.ccaa;
    document.getElementById("tipo_vivienda").value  = p.tipo_vivienda;
    document.getElementById("destino").value        = p.destino;
    document.getElementById("precio").value         = p.precio;
    document.getElementById("edad").value           = p.edad;
    document.getElementById("aportacion").value     = p.aportacion;
    document.getElementById("residente").checked    = p.residente;
    document.getElementById("discapacidad").checked = p.discapacidad;
    document.getElementById("familia_numerosa").checked = p.familia_numerosa;
    document.getElementById("municipio_rural").checked  = p.municipio_rural;
    document.getElementById("int_anual").value      = (p.int_anual * 100).toFixed(2);
    document.getElementById("com_apertura_pct").value = (p.com_apertura_pct * 100).toFixed(1);
    document.getElementById("seguros_pct").value    = (p.seguros_pct * 100).toFixed(1);
    document.getElementById("notaria").value        = p.notaria;
    document.getElementById("registro").value       = p.registro;
    document.getElementById("tasacion").value       = p.tasacion;

    ultimoResultado = data.resultado;
    ultimosParams   = p;
    renderResultados(data.resultado, p);
    document.getElementById("card-historial").style.display = "none";
    document.getElementById("btnPdf").style.display = "flex";
  } catch (e) {
    mostrarAlerta("Error cargando el cálculo: " + e.message);
  }
}

// ── Descarga PDF (helper genérico) ───────────────────────
async function _descargarPdfDesde(endpoint, filename, btnId, labelDefault) {
  if (!ultimosParams) return;
  const btn = document.getElementById(btnId);
  btn.disabled = true;
  btn.textContent = "⏳ Generando PDF…";
  try {
    const res = await fetch(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(ultimosParams),
    });
    if (!res.ok) {
      const err = await res.json();
      mostrarAlerta("Error generando PDF: " + (err.detail || "desconocido"));
      return;
    }
    const blob = await res.blob();
    const url  = URL.createObjectURL(blob);
    const a    = document.createElement("a");
    a.href     = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  } catch (e) {
    mostrarAlerta("Error de red al generar PDF: " + e.message);
  } finally {
    btn.disabled    = false;
    btn.textContent = labelDefault;
  }
}

// ── Descarga PDF español ──────────────────────────────────
function descargarPdf() {
  _descargarPdfDesde("/api/pdf", "estudio_hipotecario.pdf",
                     "btnPdf", "📄 Descargar PDF (ES)");
}

// ── Descarga PDF inglés (no residente) ───────────────────
function descargarPdfEn() {
  _descargarPdfDesde("/api/pdf/en", "mortgage_study_non_resident.pdf",
                     "btnPdfEn", "📄 Download PDF (EN) — Non-Resident");
}

// ── Reiniciar ─────────────────────────────────────────────
function reiniciar() {
  // Valores por defecto del formulario
  document.getElementById("tipo_vivienda").value   = "segunda_mano";
  document.getElementById("destino").value         = "primera_vh";
  document.getElementById("precio").value          = "250000";
  document.getElementById("edad").value            = "30";
  document.getElementById("aportacion").value      = "60000";
  document.getElementById("residente").checked     = true;
  document.getElementById("discapacidad").checked  = false;
  document.getElementById("familia_numerosa").checked = false;
  document.getElementById("municipio_rural").checked  = false;
  document.getElementById("int_anual").value       = "4.3";
  document.getElementById("com_apertura_pct").value = "1";
  document.getElementById("seguros_pct").value     = "3";
  document.getElementById("notaria").value         = "900";
  document.getElementById("registro").value        = "500";
  document.getElementById("tasacion").value        = "400";

  // Resetear CCAA a Madrid
  const sel = document.getElementById("ccaa");
  if (sel) sel.value = "madrid";

  // Limpiar resultados
  ultimoResultado = null;
  ultimosParams   = null;
  document.getElementById("alertas").innerHTML = "";
  document.getElementById("placeholder").style.display = "block";
  document.getElementById("kpis").style.display        = "none";
  document.getElementById("card-fiscal").style.display       = "none";
  document.getElementById("card-financiacion").style.display = "none";
  document.getElementById("card-amortizacion").style.display = "none";
  document.getElementById("card-historial").style.display    = "none";
  document.getElementById("btnPdf").style.display            = "none";
  document.getElementById("btnPdfEn").style.display          = "none";

  // Cerrar details avanzado si estaba abierto
  const details = document.querySelector("details");
  if (details) details.removeAttribute("open");

  // Volver al inicio suave
  document.querySelector(".panel-form").scrollIntoView({ behavior: "smooth", block: "start" });
}

// ── Init ──────────────────────────────────────────────────
cargarCCAA();
