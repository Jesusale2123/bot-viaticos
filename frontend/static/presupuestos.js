import { API_URL } from './app.js';

export function mostrarFormPresupuesto(solicitudId, presupuesto = null) {
  const isEdit = !!presupuesto;
  // Asegura que el valor del Enum sea exactamente igual al del backend
  const categorias = [
    "Transporte",
    "Hospedaje",
    "Alimentación",
    "Misceláneos"
  ];
  document.getElementById("form-presupuesto").innerHTML = `
    <form id="presupuestoForm" onsubmit="event.preventDefault(); ${isEdit ? `guardarEdicionPresupuesto(${presupuesto.id},${solicitudId})` : `crearPresupuesto(${solicitudId})`};">
      <select id="categoria" required>
        <option value="">Selecciona categoría</option>
        ${categorias.map(cat => `<option value="${cat}" ${presupuesto?.categoria === cat ? "selected" : ""}>${cat}</option>`).join("")}
      </select>
      <input type="number" id="monto_total" placeholder="Monto total" min="1" required value="${presupuesto ? presupuesto.monto_total : ''}">
      <div class="botonera">
        <button type="submit">${isEdit ? "Guardar cambios" : "Guardar"}</button>
        <button type="button" onclick="cerrarFormPresupuesto()">Cancelar</button>
      </div>
    </form>
  `;
}

export function cerrarFormPresupuesto() {
  document.getElementById("form-presupuesto").innerHTML = "";
}

export function crearPresupuesto(solicitudId) {
  const categoria = document.getElementById("categoria").value;
  const monto_total = parseInt(document.getElementById("monto_total").value, 10);

  fetch(`${API_URL}/solicitudes/${solicitudId}/presupuestos/`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Authorization": `Bearer ${window.token}`
    },
    body: JSON.stringify({ categoria, monto_total })
  })
  .then(async res => {
    if (res.ok) {
      cerrarFormPresupuesto();
      window.verSolicitud(solicitudId);
    } else {
      const data = await res.json().catch(() => ({}));
      alert(data.detail || "Error al crear presupuesto");
    }
  });
}

export function eliminarPresupuesto(presupuestoId, solicitudId) {
  if (confirm("¿Eliminar presupuesto?")) {
    fetch(`${API_URL}/presupuestos/${presupuestoId}`, {
      method: "DELETE",
      headers: { "Authorization": `Bearer ${window.token}` }
    }).then(() => window.verSolicitud(solicitudId));
  }
}

export function editarPresupuesto(presupuestoId, solicitudId) {
  fetch(`${API_URL}/presupuestos/${presupuestoId}`, {
    headers: { "Authorization": `Bearer ${window.token}` }
  })
  .then(async res => {
    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      alert(data.detail || "Error al obtener presupuesto");
      return;
    }
    return res.json();
  })
  .then(presupuesto => {
    if (!presupuesto) return;
    // Renderiza el formulario igual que en solicitudes
    const categorias = [
      "Transporte",
      "Hospedaje",
      "Alimentación",
      "Misceláneos"
    ];
    document.getElementById("form-presupuesto").innerHTML = `
      <h2>Editar Presupuesto</h2>
      <form id="editarPresupuestoForm" onsubmit="event.preventDefault(); guardarEdicionPresupuesto(${presupuestoId},${solicitudId});">
        <select id="edit-categoria" required>
          <option value="">Selecciona categoría</option>
          ${categorias.map(cat => `<option value="${cat}" ${presupuesto.categoria === cat ? "selected" : ""}>${cat}</option>`).join("")}
        </select>
        <input type="number" id="edit-monto_total" placeholder="Monto total" min="1" required value="${presupuesto.monto_total}">
        <div class="botonera">
          <button type="submit">Guardar</button>
          <button type="button" onclick="cerrarFormPresupuesto()">Cancelar</button>
        </div>
      </form>
    `;
  });
}

export function guardarEdicionPresupuesto(presupuestoId, solicitudId) {
  const categoria = document.getElementById("edit-categoria").value;
  const monto_total = parseInt(document.getElementById("edit-monto_total").value, 10);

  const categoriasValidas = ["Transporte", "Hospedaje", "Alimentación", "Misceláneos"];
  if (!categoriasValidas.includes(categoria)) {
    alert("Categoría inválida");
    return;
  }

  fetch(`${API_URL}/presupuestos/${presupuestoId}`, {
    method: "PUT",
    headers: {
      "Content-Type": "application/json",
      "Authorization": `Bearer ${window.token}`
    },
    body: JSON.stringify({ categoria, monto_total })
  })
  .then(async res => {
    if (res.ok) {
      cerrarFormPresupuesto();
      window.verSolicitud(solicitudId);
    } else {
      let data;
      try {
        data = await res.json();
      } catch {
        data = {};
      }
      alert((data && data.detail) ? data.detail : "Error al editar presupuesto");
    }
  });
}