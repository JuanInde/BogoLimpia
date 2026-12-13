let reportesCache = [];
let esAdminGlobal = false;
let mapaPrincipal = null;
let mapaResumen = null;
let mapaSelector = null;
let marcadorSelector = null;
let coordSeleccionada = null;

const transformaciones = {
  crear: { rotacion: 0, volteo: false },
  editar: { rotacion: 0, volteo: false }
};

const IMAGEN_REFERENCIA = {
  "Residuos domésticos": "https://images.unsplash.com/photo-1532996122724-e3c354a0b15b?auto=format&fit=crop&w=800&q=75",
  "Escombros": "https://images.unsplash.com/photo-1504307651254-35680f356dfd?auto=format&fit=crop&w=800&q=75",
  "Muebles u objetos grandes": "https://images.unsplash.com/photo-1555041469-a586c61ea9bc?auto=format&fit=crop&w=800&q=75",
  "Residuos vegetales": "https://images.unsplash.com/photo-1518531933037-91b2f5f229cc?auto=format&fit=crop&w=800&q=75",
  "Otros": "https://images.unsplash.com/photo-1605600659908-0ef719419d41?auto=format&fit=crop&w=800&q=75"
};

async function cargarReportes() {
  const busqueda = document.getElementById('filtro-busqueda').value;
  const estado = document.getElementById('filtro-estado').value;
  const categoria = document.getElementById('filtro-categoria').value;

  const params = new URLSearchParams({ busqueda, estado, categoria });
  const res = await fetch(`/api/reportes?${params.toString()}`);
  const data = await res.json();

  reportesCache = data.reportes || [];
  esAdminGlobal = Boolean(data.es_admin);

  document.getElementById('badge-total-nav').textContent = data.indicadores.total;
  document.getElementById('kpi-total').textContent = data.indicadores.total;
  document.getElementById('kpi-pendientes').textContent = data.indicadores.pendientes;
  document.getElementById('kpi-proceso').textContent = data.indicadores.en_revision + data.indicadores.en_atencion;
  document.getElementById('kpi-solucionados').textContent = data.indicadores.solucionados;
  document.getElementById('contador-reportes').textContent = `${reportesCache.length} reportes encontrados`;

  renderizarTarjetas(reportesCache);
  actualizarMapas(reportesCache);
}

function renderizarTarjetas(lista) {
  const grid = document.getElementById('grid-reportes');
  grid.innerHTML = '';
  lista.forEach((rep) => {
    const imgUrl = rep.foto_archivo ? `/uploads/${rep.foto_archivo}` : IMAGEN_REFERENCIA[rep.categoria];
    const badgeRef = rep.foto_archivo ? '' : `<span class="pill-ref">Imagen de referencia</span>`;
    const card = document.createElement('article');
    card.className = 'report-card';
    card.onclick = () => abrirModalDetalle(rep.id);
    card.innerHTML = `
      <div class="report-card-media">
        <img src="${imgUrl}" alt="${rep.titulo}" />
        <span class="pill-cat">${rep.categoria}</span>
        ${badgeRef}
      </div>
      <div class="report-card-body">
        <div class="report-card-top">
          <span class="muted">${rep.id}</span>
          <span class="badge">${rep.estado}</span>
        </div>
        <h3>${rep.titulo}</h3>
        <p class="muted">${rep.descripcion}</p>
        <div class="muted">${rep.direccion} — ${rep.fecha_creacion}</div>
      </div>
    `;
    grid.appendChild(card);
  });
}

function cambiarVista(vista) {
  ['resumen', 'reportes', 'mapa'].forEach((v) => {
    document.getElementById(`vista-${v}`).style.display = v === vista ? 'block' : 'none';
  });
  document.querySelectorAll('.nav-btn').forEach((btn) => {
    btn.classList.toggle('active', btn.dataset.vista === vista);
  });
  const titulos = { resumen: 'Resumen general', reportes: 'Reportes ciudadanos', mapa: 'Mapa de puntos críticos' };
  document.getElementById('titulo-vista').textContent = titulos[vista];

  setTimeout(() => {
    if (vista === 'mapa') {
      if (!mapaPrincipal) {
        mapaPrincipal = L.map('mapa-principal').setView([4.6486, -74.0835], 12);
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { attribution: '&copy; OpenStreetMap' }).addTo(mapaPrincipal);
      }
      mapaPrincipal.invalidateSize();
      actualizarMapas(reportesCache);
    }
    if (vista === 'resumen') {
      if (!mapaResumen) {
        mapaResumen = L.map('mapa-resumen').setView([4.6486, -74.0835], 12);
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { attribution: '&copy; OpenStreetMap' }).addTo(mapaResumen);
      }
      mapaResumen.invalidateSize();
      actualizarMapas(reportesCache);
    }
  }, 60);
}

function actualizarMapas(lista) {
  [mapaPrincipal, mapaResumen].forEach((mapa) => {
    if (!mapa) return;
    mapa.eachLayer((layer) => {
      if (layer instanceof L.Marker) mapa.removeLayer(layer);
    });
    lista.forEach((rep) => {
      const m = L.marker([rep.coordenadas.lat, rep.coordenadas.lng]).addTo(mapa);
      m.bindPopup(`<strong>${rep.titulo}</strong><br/>${rep.direccion}<br/>Estado: ${rep.estado}`);
    });
  });
}

function abrirModalCrear() {
  document.getElementById('modal-crear').style.display = 'flex';
  document.getElementById('crear-error').style.display = 'none';
  document.getElementById('crear-warn').style.display = 'none';
  setTimeout(() => {
    if (!mapaSelector) {
      mapaSelector = L.map('mapa-selector').setView([4.6486, -74.0835], 12);
      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { attribution: '&copy; OpenStreetMap' }).addTo(mapaSelector);
      mapaSelector.on('click', async (e) => {
        coordSeleccionada = e.latlng;
        if (marcadorSelector) mapaSelector.removeLayer(marcadorSelector);
        marcadorSelector = L.marker([e.latlng.lat, e.latlng.lng]).addTo(mapaSelector);
        document.getElementById('coord-texto').textContent = `Coordenadas: ${e.latlng.lat.toFixed(5)}, ${e.latlng.lng.toFixed(5)}`;
        const resp = await fetch(`/api/reportes/verificar-proximidad?lat=${e.latlng.lat}&lng=${e.latlng.lng}`);
        const info = await resp.json();
        const warnEl = document.getElementById('crear-warn');
        if (info.duplicado) {
          warnEl.textContent = info.mensaje;
          warnEl.style.display = 'block';
        } else {
          warnEl.style.display = 'none';
        }
      });
    }
    mapaSelector.invalidateSize();
  }, 60);
}

function cerrarModalCrear() {
  document.getElementById('modal-crear').style.display = 'none';
}

function prepararVistaPrevia(modo) {
  const input = document.getElementById(`input-foto-${modo}`);
  const file = input.files[0];
  if (!file) return;
  transformaciones[modo] = { rotacion: 0, volteo: false };
  document.getElementById(`zoom-${modo}`).value = 1;
  const img = document.getElementById(`preview-foto-${modo}`);
  img.src = URL.createObjectURL(file);
  document.getElementById(`controles-foto-${modo}`).style.display = 'block';
  actualizarEstiloPreview(modo);
}

function ajustarTransformacion(modo, deltaRot, toggleVolteo) {
  transformaciones[modo].rotacion = (transformaciones[modo].rotacion + deltaRot + 360) % 360;
  if (toggleVolteo) transformaciones[modo].volteo = !transformaciones[modo].volteo;
  actualizarEstiloPreview(modo);
}

function actualizarEstiloPreview(modo) {
  const img = document.getElementById(`preview-foto-${modo}`);
  const zoom = document.getElementById(`zoom-${modo}`).value;
  const { rotacion, volteo } = transformaciones[modo];
  img.style.transform = `rotate(${rotacion}deg) scaleX(${volteo ? -1 : 1}) scale(${zoom})`;
}

async function enviarNuevoReporte(event) {
  event.preventDefault();
  const errEl = document.getElementById('crear-error');
  errEl.style.display = 'none';

  if (!coordSeleccionada) {
    errEl.textContent = 'Debes seleccionar una ubicación en el mapa dentro de Bogotá.';
    errEl.style.display = 'block';
    return;
  }

  const formData = new FormData(event.target);
  formData.append('lat', coordSeleccionada.lat);
  formData.append('lng', coordSeleccionada.lng);

  const fileInput = document.getElementById('input-foto-crear');
  if (fileInput.files[0]) {
    formData.append('foto', fileInput.files[0]);
    formData.append('rotacion', transformaciones.crear.rotacion);
    formData.append('volteo_horizontal', transformaciones.crear.volteo);
    formData.append('zoom', document.getElementById('zoom-crear').value);
  }

  const res = await fetch('/api/reportes', { method: 'POST', body: formData });
  const data = await res.json();
  if (!res.ok) {
    errEl.textContent = data.error || 'Error al guardar el reporte.';
    errEl.style.display = 'block';
    return;
  }

  event.target.reset();
  coordSeleccionada = null;
  document.getElementById('controles-foto-crear').style.display = 'none';
  cerrarModalCrear();
  await cargarReportes();
}

function abrirModalDetalle(reporteId) {
  const rep = reportesCache.find((r) => r.id === reporteId);
  if (!rep) return;

  document.getElementById('detalle-titulo-modal').textContent = `Detalle del reporte — ${rep.id}`;
  const imgHtml = rep.foto_archivo
    ? `<img src="/uploads/${rep.foto_archivo}" class="preview-img" alt="Evidencia" />`
    : `<p class="muted">Sin evidencia fotográfica adjunta.</p>`;

  const edicionFotoHtml = rep.puede_editar_foto
    ? `<div class="editor-box">
        <strong>Gestión de fotografía</strong>
        <input type="file" id="input-foto-editar" accept="image/*" onchange="prepararVistaPrevia('editar')" />
        <div id="controles-foto-editar" style="display:none;">
          <img id="preview-foto-editar" class="preview-img" alt="Vista previa" />
          <div class="photo-controls">
            <button type="button" class="btn-secondary" onclick="ajustarTransformacion('editar', -90, false)">Girar -90°</button>
            <button type="button" class="btn-secondary" onclick="ajustarTransformacion('editar', 90, false)">Girar +90°</button>
            <button type="button" class="btn-secondary" onclick="ajustarTransformacion('editar', 0, true)">Voltear</button>
          </div>
          <label>Encuadre (Zoom): <input type="range" id="zoom-editar" min="1" max="2.2" step="0.05" value="1" oninput="actualizarEstiloPreview('editar')" /></label>
          <button type="button" class="btn-primary" onclick="guardarFotoEditada('${rep.id}')">Aplicar fotografía</button>
        </div>
        ${rep.foto_archivo ? `<button type="button" class="btn-danger" style="margin-top:8px;" onclick="eliminarFotoReporte('${rep.id}')">Quitar fotografía</button>` : ''}
      </div>`
    : '';

  const opcionesTransicion = rep.transiciones_permitidas
    .map((est) => `<option value="${est}">${est}</option>`)
    .join('');

  const adminHtml = esAdminGlobal
    ? `<div class="admin-box">
        <h4>Gestión administrativa</h4>
        ${
          rep.transiciones_permitidas.length === 0
            ? '<p class="muted">Este reporte está Cerrado y no permite nuevas transiciones.</p>'
            : `<div class="form-grid-2">
                <label>Nuevo estado
                  <select id="admin-nuevo-estado">${opcionesTransicion}</select>
                </label>
                <label>Observación administrativa *
                  <input type="text" id="admin-observacion" placeholder="Describe la gestión realizada..." />
                </label>
              </div>
              <button type="button" class="btn-primary" onclick="guardarEstadoAdmin('${rep.id}')">Guardar cambios</button>`
        }
      </div>`
    : '';

  const historialHtml = rep.historial
    .map((h) => `<li><strong>[${h.fecha}] ${h.estado}:</strong> ${h.observacion} <em>(${h.autor})</em></li>`)
    .join('');

  document.getElementById('detalle-contenido').innerHTML = `
    <div id="detalle-msg" class="alert-error" style="display:none;"></div>
    <p><span class="badge">${rep.estado}</span> — <strong>${rep.categoria}</strong></p>
    <h2>${rep.titulo}</h2>
    <p>${rep.descripcion}</p>
    <p class="muted"><strong>Dirección:</strong> ${rep.direccion} | <strong>Autor:</strong> ${rep.autor_nombre} (${rep.fecha_creacion})</p>
    ${imgHtml}
    ${edicionFotoHtml}
    ${adminHtml}
    <div class="history-box">
      <h4>Historial de trazabilidad</h4>
      <ul>${historialHtml}</ul>
    </div>
  `;
  document.getElementById('modal-detalle').style.display = 'flex';
}

function cerrarModalDetalle() {
  document.getElementById('modal-detalle').style.display = 'none';
}

async function guardarEstadoAdmin(reporteId) {
  const estado = document.getElementById('admin-nuevo-estado').value;
  const observacion = document.getElementById('admin-observacion').value;
  const res = await fetch(`/api/reportes/${reporteId}/estado`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ estado, observacion })
  });
  const data = await res.json();
  if (!res.ok) {
    const msg = document.getElementById('detalle-msg');
    msg.textContent = data.error;
    msg.style.display = 'block';
    return;
  }
  await cargarReportes();
  abrirModalDetalle(reporteId);
}

async function guardarFotoEditada(reporteId) {
  const fileInput = document.getElementById('input-foto-editar');
  if (!fileInput.files[0]) return;
  const fd = new FormData();
  fd.append('accion', 'reemplazar');
  fd.append('foto', fileInput.files[0]);
  fd.append('rotacion', transformaciones.editar.rotacion);
  fd.append('volteo_horizontal', transformaciones.editar.volteo);
  fd.append('zoom', document.getElementById('zoom-editar').value);

  const res = await fetch(`/api/reportes/${reporteId}/foto`, { method: 'POST', body: fd });
  if (res.ok) {
    await cargarReportes();
    abrirModalDetalle(reporteId);
  }
}

async function eliminarFotoReporte(reporteId) {
  const fd = new FormData();
  fd.append('accion', 'eliminar');
  const res = await fetch(`/api/reportes/${reporteId}/foto`, { method: 'POST', body: fd });
  if (res.ok) {
    await cargarReportes();
    abrirModalDetalle(reporteId);
  }
}

document.addEventListener('DOMContentLoaded', cargarReportes);
