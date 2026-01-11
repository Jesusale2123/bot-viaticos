import { API_URL } from './app.js';

export function showSolicitudes() {
  document.getElementById("profile-section").style.display = "none";
  document.getElementById("content-section").innerHTML = `
    <button onclick="toggleFormularioSolicitud()">Agregar nueva solicitud</button>
    <button onclick="toggleFiltroSolicitudes()">Buscar por filtro</button>
    <button onclick="volverAlMenu()">Volver</button>
    <div id="form-solicitud" style="display:none;"></div>
    <div id="filtro-solicitudes" style="display:none;"></div>
    <hr>
    <h3>Borradores</h3>
    <div id="lista-borradores"></div>
    <h3>Mis Solicitudes</h3>
    <div id="lista-solicitudes"></div>
  `;
  cargarBorradores();
  cargarSolicitudes();
}

// --- BORRADORES ---
export function guardarBorradorSolicitud() {
  const destino = document.getElementById("destino").value;
  const motivo = document.getElementById("motivo").value;
  const medio_transporte = document.getElementById("medio_transporte").value;
  const viaja_en_avion = document.getElementById("viaja_en_avion").checked;
  const aerolinea = document.getElementById("aerolinea").value;
  const numero_vuelo = document.getElementById("numero_vuelo").value;
  const salida_fecha = document.getElementById("salida_fecha").value;
  const regreso_fecha = document.getElementById("regreso_fecha").value;
  const comentarios = document.getElementById("comentarios").value;
  // Guardar siempre como estado BORRADOR
  const borrador = { destino, motivo, medio_transporte, viaja_en_avion, aerolinea, numero_vuelo, salida_fecha, regreso_fecha, comentarios, estado: "Borrador" };
  const username = getCurrentUsername();
  if (!username) { alert("No se pudo identificar el usuario"); return; }
  let borradores = JSON.parse(localStorage.getItem("borradores_" + username) || "[]");
  borradores.push(borrador);
  localStorage.setItem("borradores_" + username, JSON.stringify(borradores));
  alert("Borrador guardado");
  cerrarFormSolicitud();
  cargarBorradores();
}

export function cargarBorradores() {
  const username = getCurrentUsername();
  let borradores = JSON.parse(localStorage.getItem("borradores_" + username) || "[]");
  let html = "<ul>";
  if (borradores.length > 0) {
    borradores.forEach((b, idx) => {
      html += `<li><b>${b.destino || "(Sin destino)"}</b> - ${b.motivo || "(Sin motivo)"}<br>
        <div class='botonera'>
          <button onclick="editarBorradorSolicitud(${idx})">Editar</button>
          <button onclick="enviarBorradorSolicitud(${idx})">Enviar</button>
          <button onclick="eliminarBorradorSolicitud(${idx})">Eliminar</button>
        </div>
      </li>`;
    });
  } else {
    html += "<li>No hay borradores.</li>";
  }
  html += "</ul>";
  document.getElementById("lista-borradores").innerHTML = html;
}

export function editarBorradorSolicitud(idx) {
  const username = getCurrentUsername();
  let borradores = JSON.parse(localStorage.getItem("borradores_" + username) || "[]");
  const b = borradores[idx];
  document.getElementById("form-solicitud").style.display = "block";
  document.getElementById("filtro-solicitudes").style.display = "none";
  document.getElementById("form-solicitud").innerHTML = `
    <form id="solicitudForm" onsubmit="event.preventDefault(); actualizarBorradorSolicitud(${idx});">
      <input type="text" id="destino" placeholder="Destino" value="${b.destino || ''}">
      <input type="text" id="motivo" placeholder="Motivo" value="${b.motivo || ''}">
      <input type="text" id="medio_transporte" placeholder="Medio de transporte" value="${b.medio_transporte || ''}">
      <label>
        <input type="checkbox" id="viaja_en_avion" ${b.viaja_en_avion ? "checked" : ""} onchange="toggleAvionFields()"> Viaja en avión
      </label><br>
      <input type="text" id="aerolinea" placeholder="Aerolínea" value="${b.aerolinea || ''}" ${b.viaja_en_avion ? '' : 'disabled'}>
      <input type="text" id="numero_vuelo" placeholder="Número de vuelo" value="${b.numero_vuelo || ''}" ${b.viaja_en_avion ? '' : 'disabled'}>
      <input type="datetime-local" id="salida_fecha" value="${b.salida_fecha || ''}">
      <input type="datetime-local" id="regreso_fecha" value="${b.regreso_fecha || ''}">
      <input type="text" id="comentarios" placeholder="Comentarios" value="${b.comentarios || ''}">
      <button type="submit">Actualizar borrador</button>
      <button type="button" onclick="cerrarFormSolicitud()">Cancelar</button>
    </form>
  `;
  toggleAvionFields();
}

export function actualizarBorradorSolicitud(idx) {
  const username = getCurrentUsername();
  let borradores = JSON.parse(localStorage.getItem("borradores_" + username) || "[]");
  borradores[idx] = {
    destino: document.getElementById("destino").value,
    motivo: document.getElementById("motivo").value,
    medio_transporte: document.getElementById("medio_transporte").value,
    viaja_en_avion: document.getElementById("viaja_en_avion").checked,
    aerolinea: document.getElementById("aerolinea").value,
    numero_vuelo: document.getElementById("numero_vuelo").value,
    salida_fecha: document.getElementById("salida_fecha").value,
    regreso_fecha: document.getElementById("regreso_fecha").value,
    comentarios: document.getElementById("comentarios").value
  };
  localStorage.setItem("borradores_" + username, JSON.stringify(borradores));
  alert("Borrador actualizado");
  cerrarFormSolicitud();
  cargarBorradores();
}

export function eliminarBorradorSolicitud(idx) {
  const username = getCurrentUsername();
  let borradores = JSON.parse(localStorage.getItem("borradores_" + username) || "[]");
  borradores.splice(idx, 1);
  localStorage.setItem("borradores_" + username, JSON.stringify(borradores));
  cargarBorradores();
}

export function enviarBorradorSolicitud(idx) {
  const username = getCurrentUsername();
  let borradores = JSON.parse(localStorage.getItem("borradores_" + username) || "[]");
  const b = borradores[idx];
  // Validación de campos obligatorios
  if (!b.destino || !b.motivo || !b.medio_transporte || !b.salida_fecha || !b.regreso_fecha) {
    alert("Faltan datos obligatorios: destino, motivo, medio de transporte, fecha de salida y regreso.");
    return;
  }
  if (b.viaja_en_avion && (!b.aerolinea || !b.numero_vuelo)) {
    alert("Si viaja en avión, debe proporcionar aerolínea y número de vuelo.");
    return;
  }
  // Cambia el estado a ENVIADA antes de enviar
  const solicitud = { ...b, estado: "Enviada para aprobación" };
  fetch(`${API_URL}/solicitudes/`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Authorization": `Bearer ${window.token}`
    },
    body: JSON.stringify(solicitud)
  })
  .then(async res => {
    if (!res.ok) {
      const text = await res.text();
      alert("Error al enviar borrador: " + text);
      throw new Error(text);
    }
    borradores.splice(idx, 1);
    localStorage.setItem("borradores_" + username, JSON.stringify(borradores));
    cargarBorradores();
    cargarSolicitudes();
    alert("Solicitud enviada correctamente");
  });
}

function getCurrentUsername() {
  const token = window.token;
  if (!token) return null;
  try {
    const payload = JSON.parse(atob(token.split('.')[1]));
    return payload.sub;
  } catch { return null; }
}

export function volverAlMenu() {
  // Obtén el username actual desde el token
  const token = window.token;
  let username = "";
  if (token) {
    try {
      const payload = JSON.parse(atob(token.split('.')[1]));
      username = payload.sub;
    } catch {}
  }
  document.getElementById("content-section").innerHTML = "";
  document.getElementById("profile-section").style.display = "block";
  if (username) {
    window.showProfile(username);
  }
}

export function toggleFormularioSolicitud() {
  const formDiv = document.getElementById("form-solicitud");
  if (formDiv.style.display === "block") {
    formDiv.style.display = "none";
    formDiv.innerHTML = "";
  } else {
    mostrarFormularioSolicitud();
  }
}

export function toggleFiltroSolicitudes() {
  const filtroDiv = document.getElementById("filtro-solicitudes");
  if (filtroDiv.style.display === "block") {
    filtroDiv.style.display = "none";
    filtroDiv.innerHTML = "";
  } else {
    mostrarFiltroSolicitudes();
  }
}

export function mostrarFormularioSolicitud() {
  document.getElementById("form-solicitud").style.display = "block";
  document.getElementById("filtro-solicitudes").style.display = "none";
  document.getElementById("form-solicitud").innerHTML = `
    <form id="solicitudForm" onsubmit="event.preventDefault(); crearSolicitud();">
      <input type="text" id="destino" placeholder="Destino" required>
      <input type="text" id="motivo" placeholder="Motivo" required>
      <input type="text" id="medio_transporte" placeholder="Medio de transporte" required>
      <label>
        <input type="checkbox" id="viaja_en_avion" onchange="toggleAvionFields()"> Viaja en avión
      </label><br>
      <input type="text" id="aerolinea" placeholder="Aerolínea" disabled required>
      <input type="text" id="numero_vuelo" placeholder="Número de vuelo" disabled required>
      <input type="datetime-local" id="salida_fecha" required>
      <input type="datetime-local" id="regreso_fecha" required>
      <input type="text" id="comentarios" placeholder="Comentarios" required>
      <button type="submit">Guardar</button>
      <button type="button" onclick="guardarBorradorSolicitud()">Guardar como borrador</button>
      <button type="button" onclick="cerrarFormSolicitud()">Cancelar</button>
    </form>
  `;
  toggleAvionFields();
}

export function cerrarFormSolicitud() {
  document.getElementById("form-solicitud").style.display = "none";
  document.getElementById("form-solicitud").innerHTML = "";
}

export function mostrarFiltroSolicitudes() {
  document.getElementById("filtro-solicitudes").style.display = "block";
  document.getElementById("form-solicitud").style.display = "none";
  document.getElementById("filtro-solicitudes").innerHTML = `
    <form onsubmit="event.preventDefault(); cargarSolicitudes(true);">
      <input type="date" id="filtro-salida">
      <input type="date" id="filtro-regreso">
      <input type="text" id="filtro-destino" placeholder="Destino">
      <button type="submit">Buscar</button>
      <button type="button" onclick="cerrarFiltroSolicitudes()">Cerrar</button>
    </form>
  `;
}

export function cerrarFiltroSolicitudes() {
  document.getElementById("filtro-solicitudes").style.display = "none";
  document.getElementById("filtro-solicitudes").innerHTML = "";
}

export function cargarSolicitudes(usandoFiltro = false) {
  let url = `${API_URL}/solicitudes/`;
  let params = [];
  if (usandoFiltro) {
    const salida = document.getElementById("filtro-salida").value;
    const regreso = document.getElementById("filtro-regreso").value;
    const destino = document.getElementById("filtro-destino").value;
    if (salida) params.push(`salida_fecha=${salida}`);
    if (regreso) params.push(`regreso_fecha=${regreso}`);
    if (destino) params.push(`destino=${encodeURIComponent(destino)}`);
    if (params.length) url += "?" + params.join("&");
  }
  fetch(url, { headers: { "Authorization": `Bearer ${window.token}` } })
  .then(async res => {
    if (!res.ok) {
      const text = await res.text();
      alert("Error del servidor: " + text);
      throw new Error(text);
    }
    return res.json();
  })
  .then(data => {
    let html = "<ul>";
    if (Array.isArray(data) && data.length > 0) {
      data.forEach(s => {
        html += `
          <li>
            <b>${s.destino}</b> (${s.salida_fecha} - ${s.regreso_fecha})<br>
            <span style="font-size:0.95em;"><b>Estado:</b> ${s.estado}</span><br>
            Motivo: ${s.motivo}<br>
            Medio de transporte: ${s.medio_transporte}<br>
            <div class="botonera">
              <button onclick="verSolicitud(${s.id})">Ver solicitud</button>
              ${!['Aprobada', 'Terminada'].includes(s.estado) ? `<button onclick="editarSolicitud(${s.id})">Editar</button>` : ''}
              ${!['Aprobada', 'Terminada'].includes(s.estado) ? `<button onclick="eliminarSolicitud(${s.id})">Eliminar</button>` : ''}
            </div>
          </li>
        `;
      });
    } else {
      html += "<li>No hay solicitudes.</li>";
    }
    html += "</ul>";
    document.getElementById("lista-solicitudes").innerHTML = html;
  });
}

export function editarSolicitud(id) {
  // Trae los datos actuales de la solicitud
  fetch(`${API_URL}/solicitudes/${id}`, {
    headers: { "Authorization": `Bearer ${window.token}` }
  })
  .then(res => res.json())
  .then(s => {
    let html = `
      <h2>Editar Solicitud</h2>
      <form id="editarSolicitudForm" onsubmit="event.preventDefault(); guardarEdicionSolicitud(${id});">
        <input type="text" id="edit-destino" placeholder="Destino" value="${s.destino}" required>
        <input type="text" id="edit-motivo" placeholder="Motivo" value="${s.motivo}" required>
        <input type="text" id="edit-medio_transporte" placeholder="Medio de transporte" value="${s.medio_transporte}" required>
        <label>
          <input type="checkbox" id="edit-viaja_en_avion" ${s.viaja_en_avion ? "checked" : ""} onchange="toggleAvionFieldsEdit()"> Viaja en avión
        </label><br>
        <input type="text" id="edit-aerolinea" placeholder="Aerolínea" value="${s.aerolinea || ""}" ${s.viaja_en_avion ? "" : "disabled"} required>
        <input type="text" id="edit-numero_vuelo" placeholder="Número de vuelo" value="${s.numero_vuelo || ""}" ${s.viaja_en_avion ? "" : "disabled"} required>
        <input type="datetime-local" id="edit-salida_fecha" value="${s.salida_fecha ? s.salida_fecha.substring(0,16) : ""}" required>
        <input type="datetime-local" id="edit-regreso_fecha" value="${s.regreso_fecha ? s.regreso_fecha.substring(0,16) : ""}" required>
        <input type="text" id="edit-comentarios" placeholder="Comentarios" value="${s.comentarios || ""}">
        <button type="submit">Guardar</button>
        <button type="button" onclick="showSolicitudes()">Cancelar</button>
      </form>
    `;
    document.getElementById("content-section").innerHTML = html;
    document.getElementById("profile-section").style.display = "none";
    // Aplica el toggle inicial
    window.toggleAvionFieldsEdit = function() {
      const check = document.getElementById("edit-viaja_en_avion");
      const aerolinea = document.getElementById("edit-aerolinea");
      const numero_vuelo = document.getElementById("edit-numero_vuelo");
      if (check && aerolinea && numero_vuelo) {
        if (check.checked) {
          aerolinea.disabled = false;
          numero_vuelo.disabled = false;
          aerolinea.required = true;
          numero_vuelo.required = true;
        } else {
          aerolinea.disabled = true;
          numero_vuelo.disabled = true;
          aerolinea.required = false;
          numero_vuelo.required = false;
          aerolinea.value = "";
          numero_vuelo.value = "";
        }
      }
    };
    window.toggleAvionFieldsEdit();
  });
}

// Función para guardar la edición (PUT)
export function guardarEdicionSolicitud(id) {
  const destino = document.getElementById("edit-destino").value;
  const motivo = document.getElementById("edit-motivo").value;
  const medio_transporte = document.getElementById("edit-medio_transporte").value;
  const viaja_en_avion = document.getElementById("edit-viaja_en_avion").checked;
  const aerolinea = document.getElementById("edit-aerolinea").value;
  const numero_vuelo = document.getElementById("edit-numero_vuelo").value;
  const salida_fecha = document.getElementById("edit-salida_fecha").value;
  const regreso_fecha = document.getElementById("edit-regreso_fecha").value;
  const comentarios = document.getElementById("edit-comentarios").value;

  fetch(`${API_URL}/solicitudes/${id}`, {
    method: "PUT",
    headers: {
      "Content-Type": "application/json",
      "Authorization": `Bearer ${window.token}`
    },
    body: JSON.stringify({
      destino,
      motivo,
      medio_transporte,
      viaja_en_avion,
      aerolinea,
      numero_vuelo,
      salida_fecha,
      regreso_fecha,
      comentarios
    })
  })
  .then(async res => {
    if (res.ok) {
      alert("Solicitud actualizada correctamente");
      showSolicitudes();
    } else {
      const data = await res.json().catch(() => ({}));
      alert(data.detail || "Error al actualizar la solicitud");
    }
  });
}

export function eliminarSolicitud(id) {
  if (confirm("¿Eliminar solicitud?")) {
    fetch(`${API_URL}/solicitudes/${id}`, {
      method: "DELETE",
      headers: { "Authorization": `Bearer ${window.token}` }
    }).then(() => cargarSolicitudes());
  }
}

export function verSolicitud(id) {
  fetch(`${API_URL}/solicitudes/${id}`, {
    headers: { "Authorization": `Bearer ${window.token}` }
  })
  .then(res => res.json())
  .then(async s => {
    let html = `
      <button onclick="showSolicitudes()">Volver</button>
      <h2>Solicitud: ${s.destino}</h2>
      <p><b>ID de la solicitud:</b> ${s.id}</p>
      <p><b>Estado:</b> ${s.estado}</p>
      <p><b>Motivo:</b> ${s.motivo}</p>
      <p><b>Medio de transporte:</b> ${s.medio_transporte}</p>
      <p><b>Viaja en avión:</b> ${s.viaja_en_avion ? "Sí" : "No"}</p>
      ${s.viaja_en_avion ? `<p><b>Aerolínea:</b> ${s.aerolinea}</p>
      <p><b>Número de vuelo:</b> ${s.numero_vuelo}</p>` : ""}
      <p><b>Salida:</b> ${s.salida_fecha}</p>
      <p><b>Regreso:</b> ${s.regreso_fecha}</p>
      <p><b>Clima:</b> ${s.clima ? s.clima : "No especificado"}</p>
      <p><b>Comentarios:</b> ${s.comentarios}</p>
      <p><b>Creado en:</b> ${s.creado_en}</p>
      <hr>
      <h3>Presupuestos</h3>
      ${!['Aprobada', 'Terminada'].includes(s.estado) ? `<button onclick="mostrarFormPresupuesto(${s.id})">Añadir presupuesto</button>` : ""}
      <div id="form-presupuesto"></div>
      <ul id="lista-presupuestos"></ul>
    `;
    document.getElementById("content-section").innerHTML = html;
    document.getElementById("profile-section").style.display = "none";

    // Renderizar presupuestos y cargar gastos reales
    const listaPresupuestos = document.getElementById("lista-presupuestos");
    if (s.presupuestos && s.presupuestos.length > 0) {
      for (const p of s.presupuestos) {
        // Calcular monto disponible (monto_total - suma de gastos)
        let montoGastado = 0;
        let gastosHtml = '<li>Cargando gastos...</li>';
        // Renderiza el presupuesto con placeholder de gastos
        const presupuestoLi = document.createElement('li');
        presupuestoLi.innerHTML = `
          <b>${p.categoria}</b>: $${p.monto_total} <br>
          <span style="font-size:0.9em;">Gastado: <span class="gastado-${p.id}">$0</span> | Disponible: <span class="disponible-${p.id}">$${p.monto_total}</span></span>
          <div class="botonera">
            ${s.estado === 'Aprobada' ? `<button onclick=\"mostrarFormGasto(${p.id},0)\">Añadir gasto</button>` : ''}
            ${(s.estado === 'Rechazada' || s.estado === 'Enviada para aprobación') ? `<button onclick=\"editarPresupuesto(${p.id},${s.id})">Editar</button><button onclick=\"eliminarPresupuesto(${p.id},${s.id})">Eliminar</button>` : ''}
          </div>
          <div id="form-gasto-${p.id}"></div>
          <ul id="gastos-list-${p.id}">${gastosHtml}</ul>
        `;
        listaPresupuestos.appendChild(presupuestoLi);
        // Cargar gastos reales desde el endpoint
        fetch(`${API_URL}/presupuestos/${p.id}/gastos/`, {
          headers: { 'Authorization': `Bearer ${window.token}` }
        })
        .then(res => res.json())
        .then(gastos => {
          let montoGastado = 0;
          let gastosHtml = '';
          if (Array.isArray(gastos) && gastos.length > 0) {
            montoGastado = gastos.reduce((acc, g) => acc + g.monto, 0);
            gastosHtml = gastos.map(g => `<li>${g.descripcion}: $${g.monto}</li>`).join("");
          } else {
            gastosHtml = '<li>No hay gastos.</li>';
          }
          const montoDisponible = p.monto_total - montoGastado;
          // Actualiza los valores en el DOM
          presupuestoLi.querySelector(`.gastado-${p.id}`).textContent = `$${montoGastado}`;
          presupuestoLi.querySelector(`.disponible-${p.id}`).textContent = `$${montoDisponible}`;
          presupuestoLi.querySelector(`#gastos-list-${p.id}`).innerHTML = gastosHtml;
          // Actualiza el botón de añadir gasto con el monto disponible correcto
          const addBtn = presupuestoLi.querySelector('.botonera button');
          if (addBtn && s.estado === 'Aprobada') {
            addBtn.setAttribute('onclick', `mostrarFormGasto(${p.id}, ${montoDisponible})`);
          }
        });
      }
    } else {
      listaPresupuestos.innerHTML = "<li>No hay presupuestos.</li>";
    }
    // Botón editar solicitud solo si NO está aprobada ni terminada
    if (!['Aprobada', 'Terminada'].includes(s.estado)) {
      const btn = document.createElement('button');
      btn.textContent = 'Editar solicitud';
      btn.onclick = () => editarSolicitud(s.id);
      document.getElementById("content-section").appendChild(btn);
    }

    // Función para mostrar el formulario de gasto
    window.mostrarFormGasto = function(presupuestoId, montoDisponible) {
      const formDiv = document.getElementById(`form-gasto-${presupuestoId}`);
      formDiv.innerHTML = `
        <form onsubmit="event.preventDefault(); registrarGasto(${presupuestoId}, ${montoDisponible});">
          <input type='text' id='gasto-descripcion-${presupuestoId}' placeholder='Descripción del gasto'>
          <input type='number' id='gasto-monto-${presupuestoId}' placeholder='Monto' min='1' max='${montoDisponible}' required>
          <input type='file' id='gasto-imagen-${presupuestoId}' accept='image/*'>
          <div class='botonera'>
            <button type='submit'>Guardar gasto</button>
            <button type='button' onclick='document.getElementById("form-gasto-${presupuestoId}").innerHTML = ""'>Cancelar</button>
          </div>
        </form>
      `;
    };

    // Función para registrar el gasto
    window.registrarGasto = function(presupuestoId, montoDisponible) {
      const descripcion = document.getElementById(`gasto-descripcion-${presupuestoId}`).value;
      const monto = parseInt(document.getElementById(`gasto-monto-${presupuestoId}`).value, 10);
      const imagenInput = document.getElementById(`gasto-imagen-${presupuestoId}`);
      const file = imagenInput ? imagenInput.files[0] : null;

      if ((!descripcion && !file) || isNaN(monto) || monto < 1) {
        alert('Debes ingresar una descripción o adjuntar una imagen, y un monto válido.');
        return;
      }
      if (monto > montoDisponible) {
        alert('El monto excede el disponible');
        return;
      }

      // Función para enviar el gasto al backend
      function enviarGasto(imagen_base64 = null) {
        const body = { monto };
        if (descripcion) body.descripcion = descripcion;
        if (imagen_base64) body.imagen_base64 = imagen_base64;
        fetch(`${API_URL}/presupuestos/${presupuestoId}/gastos/`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${window.token}`
          },
          body: JSON.stringify(body)
        })
        .then(async res => {
          if (res.ok) {
            // Recargar la solicitud para mostrar los gastos actualizados
            verSolicitud(s.id);
          } else {
            const data = await res.json().catch(() => ({}));
            alert(data.detail || 'Error al registrar gasto');
          }
        });
      }

      if (file) {
        const reader = new FileReader();
        reader.onload = function(e) {
          const imagen_base64 = e.target.result.split(',')[1];
          enviarGasto(imagen_base64);
        };
        reader.readAsDataURL(file);
      } else {
        enviarGasto();
      }
    };
  });
}

export function crearSolicitud() {
  const destino = document.getElementById("destino").value;
  const motivo = document.getElementById("motivo").value;
  const medio_transporte = document.getElementById("medio_transporte").value;
  const viaja_en_avion = document.getElementById("viaja_en_avion").checked;
  const aerolinea = document.getElementById("aerolinea").value;
  const numero_vuelo = document.getElementById("numero_vuelo").value;
  const salida_fecha = document.getElementById("salida_fecha").value;
  const regreso_fecha = document.getElementById("regreso_fecha").value;
  const comentarios = document.getElementById("comentarios").value;

  fetch(`${API_URL}/solicitudes/`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Authorization": `Bearer ${window.token}`
    },
    body: JSON.stringify({
      destino,
      motivo,
      medio_transporte,
      viaja_en_avion,
      aerolinea,
      numero_vuelo,
      salida_fecha,
      regreso_fecha,
      comentarios
    })
  })
  .then(async res => {
    if (res.ok) {
      alert("Solicitud creada correctamente");
      cerrarFormSolicitud();
      cargarSolicitudes();
    } else {
      const data = await res.json().catch(() => ({}));
      alert(data.detail || "Error al crear la solicitud");
    }
  });
}

export function showAdminSolicitudes() {
  document.getElementById("profile-section").style.display = "none";
  document.getElementById("content-section").innerHTML = `
    <button onclick="volverAlMenu()">Volver al menú</button>
    <h2>Solicitudes de todos los usuarios</h2>
    <div id='kanban-solicitudes'></div>
  `;

  fetch(`${API_URL}/admin/solicitudes`, {
    headers: { "Authorization": `Bearer ${window.token}` }
  })
  .then(res => res.json())
  .then(data => {
    // Agrupa por estado
    const estados = ["Enviada para aprobación", "Aprobada", "Rechazada", "Terminada"];
    let html = `
      <h2 style="text-align:center;margin-bottom:24px;">Solicitudes de todos los usuarios</h2>
      <div class="kanban-board">
        ${estados.map(estado => {
          const solicitudes = data.filter(s => s.estado === estado);
          return `
            <div class="kanban-column">
              <div class="kanban-column-header">
                <h3>${estado}</h3>
                <span class="kanban-count">${solicitudes.length}</span>
              </div>
              <ul>
                ${solicitudes.map(s => `
                  <li class="kanban-card">
                    <b>${s.destino}</b><br>
                    <span class="kanban-user">Usuario: ${s.username || s.user_id}</span><br>
                    <button onclick="verAdminSolicitud(${s.id})">Mostrar solicitud</button>
                  </li>
                `).join('')}
              </ul>
            </div>
          `;
        }).join('')}
      </div>
    `;
    document.getElementById("kanban-solicitudes").innerHTML = html;
  });
}

// Mostrar detalles y cambiar estado
window.verAdminSolicitud = function(id) {
  fetch(`${API_URL}/solicitudes/${id}`, {
    headers: { "Authorization": `Bearer ${window.token}` }
  })
  .then(res => res.json())
  .then(s => {
    let html = `
      <button onclick="showAdminSolicitudes()">Volver</button>
      <h2>Solicitud: ${s.destino}</h2>
      <p><b>ID de la solicitud:</b> ${s.id}</p>
      <p><b>Usuario ID:</b> ${s.user_id}</p>
      <p><b>Usuario:</b> ${s.username ? s.username : "(no disponible)"}</p>
      <p><b>Motivo:</b> ${s.motivo}</p>
      <p><b>Medio de transporte:</b> ${s.medio_transporte}</p>
      <p><b>Viaja en avión:</b> ${s.viaja_en_avion ? "Sí" : "No"}</p>
      ${s.viaja_en_avion ? `<p><b>Aerolínea:</b> ${s.aerolinea}</p>
      <p><b>Número de vuelo:</b> ${s.numero_vuelo}</p>` : ""}
      <p><b>Salida:</b> ${s.salida_fecha}</p>
      <p><b>Regreso:</b> ${s.regreso_fecha}</p>
      <p><b>Clima:</b> ${s.clima ? s.clima : "No especificado"}</p>
      <p><b>Comentarios:</b> ${s.comentarios}</p>
      <p><b>Estado actual:</b> ${s.estado}</p>
      <div class="cambiar-estado-block">
        <form id="form-estado" onsubmit="event.preventDefault(); cambiarEstadoSolicitud(${s.id});">
          <label for="nuevo-estado"><b>Cambiar estado:</b></label>
          <div style="display:flex;gap:12px;align-items:center;margin-top:6px;">
            <select id="nuevo-estado" style="max-width:220px;">
              <option value="Enviada para aprobación">Enviada para aprobación</option>
              <option value="Aprobada">Aprobada</option>
              <option value="Rechazada">Rechazada</option>
              <option value="Terminada">Terminada</option>
            </select>
            <button type="submit">Actualizar</button>
          </div>
        </form>
      </div>
      <p><b>Creado en:</b> ${s.creado_en}</p>
      <hr>
      <h3>Presupuestos</h3>
      <ul>
    `;

    if (s.presupuestos && s.presupuestos.length > 0) {
      html += `
        <table class="tabla-presupuestos-admin">
          <thead>
            <tr>
              <th class="tabla-presupuestos-admin-categoria">Categoría</th>
              <th class="tabla-presupuestos-admin-monto">Monto total</th>
              <th class="gasto-total-admin">Gastado</th>
              <th class="gasto-disponible-admin">Disponible</th>
              <th class="tabla-presupuestos-admin-gastos">Gastos</th>
            </tr>
          </thead>
          <tbody id="admin-presupuestos-list"></tbody>
        </table>
      `;
      // Llenar la tabla con los presupuestos y sus gastos
      s.presupuestos.forEach(p => {
        fetch(`${API_URL}/presupuestos/${p.id}/gastos/`, {
          headers: { 'Authorization': `Bearer ${window.token}` }
        })
        .then(res => res.json())
        .then(gastos => {
          let montoGastado = 0;
          let gastosHtml = '';
          if (Array.isArray(gastos) && gastos.length > 0) {
            montoGastado = gastos.reduce((acc, g) => acc + g.monto, 0);
            gastosHtml = `<ul class='gastos-list-admin'>` +
              gastos.map(g => `<li><span class='gasto-desc-admin'>${g.descripcion}</span>: <span class='gasto-monto-admin'>$${g.monto}</span></li>`).join("") +
              '</ul>';
          } else {
            gastosHtml = '<span class="gastos-vacio-admin">No hay gastos.</span>';
          }
          const montoDisponible = p.monto_total - montoGastado;
          const rowHtml = `
            <tr class="tabla-presupuestos-admin-row">
              <td class="tabla-presupuestos-admin-categoria">${p.categoria}</td>
              <td class="tabla-presupuestos-admin-monto">$${p.monto_total}</td>
              <td class="gasto-total-admin">$${montoGastado}</td>
              <td class="gasto-disponible-admin">$${montoDisponible}</td>
              <td class="tabla-presupuestos-admin-gastos">${gastosHtml}</td>
            </tr>
          `;
          document.getElementById("admin-presupuestos-list").innerHTML += rowHtml;
        });
      });
    } else {
      html += "<p>No hay presupuestos.</p>";
    }
    html += "</ul>";
    document.getElementById("content-section").innerHTML = html;
    document.getElementById("nuevo-estado").value = s.estado;
  });
};

window.cambiarEstadoSolicitud = function(id) {
  const estado = document.getElementById("nuevo-estado").value;
  fetch(`${API_URL}/solicitudes/${id}/estado`, {
    method: "PUT",
    headers: {
      "Content-Type": "application/json",
      "Authorization": `Bearer ${window.token}`
    },
    body: JSON.stringify({ estado })
  })
  .then(async res => {
    if (res.ok) {
      alert("Estado actualizado");
      showAdminSolicitudes();
    } else {
      const data = await res.json().catch(() => ({}));
      alert(data.detail || "Error al actualizar el estado");
    }
  });
};