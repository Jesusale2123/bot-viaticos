import { API_URL } from './app.js';

export function showRegister() {
  document.getElementById("auth-section").style.display = "none";
  document.getElementById("register-section").style.display = "block";
  document.getElementById("profile-section").style.display = "none";
}

export function showLogin() {
  document.getElementById("auth-section").style.display = "block";
  document.getElementById("register-section").style.display = "none";
  document.getElementById("profile-section").style.display = "none";
}

export function login() {
  const usernameOrEmail = document.getElementById("username").value;
  const password = document.getElementById("password").value;

  fetch(`${API_URL}/token`, {
    method: "POST",
    headers: {"Content-Type": "application/x-www-form-urlencoded"},
    body: `username=${encodeURIComponent(usernameOrEmail)}&password=${encodeURIComponent(password)}`
  })
  .then(res => res.json())
  .then(data => {
    if (data.access_token) {
      window.token = data.access_token;
      // Decodifica el token para obtener el username real
      const payload = JSON.parse(atob(data.access_token.split('.')[1]));
      const username = payload.sub;
      showProfile(username);
    } else {
      alert("Correo o contraseña incorrectos");
    }
  });
}

export function register() {
  const username = document.getElementById("new-username").value;
  const email = document.getElementById("new-email").value;
  const full_name = document.getElementById("new-fullname").value;
  const password = document.getElementById("new-password").value;
  const admin_key = document.getElementById("new-admin-key").value; // Nuevo

  if (!username || !email || !full_name || !password) {
    alert("Por favor, completa todos los campos.");
    return;
  }

  fetch(`${API_URL}/register`, {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({username, email, full_name, password, admin_key})
  })
  .then(async res => {
    if (res.ok) {
      alert("¡Usuario registrado!");
      showLogin();
    } else {
      const data = await res.json();
      alert(data.detail || JSON.stringify(data) || "Error al registrar");
    }
  });
}

export function showProfile(username) {
  document.getElementById("auth-section").style.display = "none";
  document.getElementById("register-section").style.display = "none";
  document.getElementById("profile-section").style.display = "block";
  document.getElementById("user-name").textContent = username;
  document.getElementById("content-section").innerHTML = "";

  setTimeout(() => {
    // Elimina el botón de admin si ya existe
    const oldAdminBtn = document.getElementById("admin-solicitudes-btn");
    if (oldAdminBtn) oldAdminBtn.remove();
    // Elimina el <li> completo si existe
    const oldAdminLi = document.getElementById("admin-solicitudes-li");
    if (oldAdminLi) oldAdminLi.remove();

    // Consulta el perfil para saber si es admin
    fetch(`${API_URL}/users/${username}`, {
      headers: { "Authorization": `Bearer ${window.token}` }
    })
    .then(res => res.json())
    .then(data => {
      if (data.admin) {
        // Busca el <ul> de opciones
        const ul = document.querySelector("#profile-section ul");
        // Evita duplicados
        if (ul && !document.getElementById("admin-solicitudes-li")) {
          const li = document.createElement("li");
          li.id = "admin-solicitudes-li";
          const adminBtn = document.createElement("button");
          adminBtn.textContent = "Administrar solicitudes de usuarios";
          adminBtn.id = "admin-solicitudes-btn";
          adminBtn.onclick = () => window.showAdminSolicitudes();
          li.appendChild(adminBtn);
          ul.appendChild(li);
        }
      }
    });
  }, 0);
}

export function fetchUserProfile(username) {
  fetch(`${API_URL}/users/${username}`, {
    headers: {
      "Authorization": `Bearer ${window.token}`
    }
  })
  .then(res => res.json())
  .then(data => {
    if (data.username) {
      showProfile(data.username);
    } else {
      alert("No se pudo obtener el perfil.");
    }
  });
}

export function logout() {
  window.token = "";
  showLogin();
  document.getElementById("profile-section").style.display = "none";
  document.getElementById("content-section").innerHTML = ""; 
}