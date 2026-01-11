// Variables globales
export const API_URL = "http://127.0.0.1:8000";
window.token = "";

// Importa todos los módulos
import * as auth from './auth.js';
import * as solicitudes from './solicitudes.js';
import * as presupuestos from './presupuestos.js';
import * as ui from './ui.js';

// Expón funciones globales para los onclick del HTML
window.login = auth.login;
window.register = auth.register;
window.showRegister = auth.showRegister;
window.showLogin = auth.showLogin;
window.showProfile = auth.showProfile;
window.logout = auth.logout;

window.showSolicitudes = solicitudes.showSolicitudes;
window.cargarSolicitudes = solicitudes.cargarSolicitudes;
window.verSolicitud = solicitudes.verSolicitud;
window.editarSolicitud = solicitudes.editarSolicitud;
window.eliminarSolicitud = solicitudes.eliminarSolicitud;
window.toggleFormularioSolicitud = solicitudes.toggleFormularioSolicitud;
window.toggleFiltroSolicitudes = solicitudes.toggleFiltroSolicitudes;
window.mostrarFormularioSolicitud = solicitudes.mostrarFormularioSolicitud;
window.cerrarFormSolicitud = solicitudes.cerrarFormSolicitud;
window.mostrarFiltroSolicitudes = solicitudes.mostrarFiltroSolicitudes;
window.cerrarFiltroSolicitudes = solicitudes.cerrarFiltroSolicitudes;
window.volverAlMenu = solicitudes.volverAlMenu;
window.crearSolicitud = solicitudes.crearSolicitud;
window.guardarEdicionSolicitud = solicitudes.guardarEdicionSolicitud;
window.showAdminSolicitudes = solicitudes.showAdminSolicitudes;
window.enviarBorradorSolicitud = solicitudes.enviarBorradorSolicitud;
window.guardarBorradorSolicitud = solicitudes.guardarBorradorSolicitud;
window.editarBorradorSolicitud = solicitudes.editarBorradorSolicitud;
window.actualizarBorradorSolicitud = solicitudes.actualizarBorradorSolicitud;
window.eliminarBorradorSolicitud = solicitudes.eliminarBorradorSolicitud;

window.mostrarFormPresupuesto = presupuestos.mostrarFormPresupuesto;
window.cerrarFormPresupuesto = presupuestos.cerrarFormPresupuesto;
window.crearPresupuesto = presupuestos.crearPresupuesto;
window.eliminarPresupuesto = presupuestos.eliminarPresupuesto;
window.editarPresupuesto = presupuestos.editarPresupuesto;
window.guardarEdicionPresupuesto = presupuestos.guardarEdicionPresupuesto;

window.showChat = ui.showChat;
window.sendToBot = ui.sendToBot;
window.toggleAvionFields = ui.toggleAvionFields;
