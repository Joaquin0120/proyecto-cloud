import { obtenerSesion, cerrarSesion } from "./sesion.js";

const API_BASE_URL = "/api";

// Llama a la API (con el token si hay sesión) y devuelve el JSON; lanza el mensaje del servidor si falla
async function llamarApi(ruta, metodo = "GET", datos) {
  const token = obtenerSesion()?.token;
  const cabeceras = {
    ...(datos && { "Content-Type": "application/json" }),
    ...(token && { Authorization: `Bearer ${token}` })
  };

  const respuesta = await fetch(`${API_BASE_URL}${ruta}`, {
    method: metodo,
    headers: cabeceras,
    body: datos && JSON.stringify(datos)
  });
  const cuerpo = await respuesta.json().catch(() => ({}));

  if (respuesta.status === 401 && token) cerrarSesion();
  if (!respuesta.ok) throw new Error(cuerpo.mensaje || `Error ${respuesta.status}`);
  return cuerpo;
}

export const registrarUsuario = datos => llamarApi("/registro", "POST", datos);
export const iniciarSesion = datos => llamarApi("/login", "POST", datos);
export const listarProductos = desde =>
  llamarApi(`/productos${desde ? `?desde=${encodeURIComponent(desde)}` : ""}`);
export const crearProducto = datos => llamarApi("/productos", "POST", datos);
export const actualizarProducto = (id, datos) => llamarApi(`/productos/${encodeURIComponent(id)}`, "PUT", datos);
export const eliminarProducto = id => llamarApi(`/productos/${encodeURIComponent(id)}`, "DELETE");
export const obtenerAnalitica = () => llamarApi("/analitica");
