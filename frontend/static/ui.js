import { API_URL } from './app.js';

export function showChat() {
  document.getElementById("content-section").innerHTML = `
    <div id="chatContainer">
      <div id="chatMessages" class="chat-messages"></div>
      <div class="chat-input-area">
        <textarea id="chatInput" placeholder="Escribe algo..."></textarea>
        <input type="file" id="chatImageInput" accept="image/*">
        <button id="sendBotBtn">Enviar</button>
      </div>
    </div>
  `;

  document.getElementById("sendBotBtn").addEventListener("click", sendToBot);
}

function escapeHtml(text) {
  const map = {
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#039;',
  };
  return text.replace(/[&<>"']/g, function(m) { return map[m]; });
}

let chatHistory = [];

export function sendToBot() {
  const message = document.getElementById("chatInput").value.trim();
  const token = window.token || localStorage.getItem("authToken");
  const chatBox = document.getElementById("chatMessages");
  const imageInput = document.getElementById("chatImageInput");
  const file = imageInput.files[0];

  if (!message && !file) {
    alert("Escribe un mensaje o adjunta una imagen.");
    return;
  }

  // Mostrar mensaje del usuario
  if (message) {
    chatBox.innerHTML += `<div class="message user-message">${escapeHtml(message)}</div>`;
  }
  document.getElementById("chatInput").value = "";

  // Mostrar loading
  const loadingMsg = document.createElement("div");
  loadingMsg.className = "message bot-message loading";
  loadingMsg.innerText = "Escribiendo...";
  loadingMsg.id = "loading-message";
  chatBox.appendChild(loadingMsg);
  chatBox.scrollTop = chatBox.scrollHeight;

  // Verificar token
  if (!token) {
    document.getElementById("loading-message")?.remove();
    chatBox.innerHTML += `<div class="message bot-message error">⚠️ No se ha proporcionado un token de autenticación.</div>`;
    return;
  }

  // Procesar imagen si existe
  if (file) {
    const reader = new FileReader();
    reader.onload = function(e) {
      const imagen_base64 = e.target.result.split(',')[1];
      enviarMensajeAlBot(message, imagen_base64, token, chatBox);
    };
    reader.readAsDataURL(file);
  } else {
    enviarMensajeAlBot(message, null, token, chatBox);
  }
}

function enviarMensajeAlBot(message, imagen_base64, token, chatBox) {
  const payload = { mensaje: message, historial: chatHistory };
  if (imagen_base64) payload.imagen_base64 = imagen_base64;

  fetch(`${API_URL}/chat`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Authorization": `Bearer ${token}`
    },
    body: JSON.stringify(payload)
  })
  .then(res => res.json())
  .then(data => {
    document.getElementById("loading-message")?.remove();

    const respuesta = data.respuesta || data.error || "Sin respuesta";

    // Solo muestra la respuesta del bot, sin parseos especiales
    chatBox.innerHTML += `<div class="message bot-message" style="white-space: pre-wrap;">${escapeHtml(respuesta)}</div>`;
    chatBox.scrollTop = chatBox.scrollHeight;

    chatHistory.push({ role: "assistant", content: respuesta });
  })
  .catch(err => {
    document.getElementById("loading-message")?.remove();
    chatBox.innerHTML += `<div class="message bot-message error">❌ Error: ${escapeHtml(err.message)}</div>`;
    chatBox.scrollTop = chatBox.scrollHeight;
  });
}

// Utilidad para alternar campos de avión en el formulario
export function toggleAvionFields() {
  const check = document.getElementById("viaja_en_avion");
  const aerolinea = document.getElementById("aerolinea");
  const numero_vuelo = document.getElementById("numero_vuelo");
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
}