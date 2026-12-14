const CLAVE = "agroconecta_usuario";

// Devuelve el usuario guardado o null si no hay sesión
export function obtenerSesion() {
  try {
    return JSON.parse(localStorage.getItem(CLAVE));
  } catch {
    return null;
  }
}

// Guarda los datos del usuario (nunca la contraseña)
export function guardarSesion(usuario) {
  try {
    localStorage.setItem(CLAVE, JSON.stringify(usuario));
  } catch (error) {
    console.error(error);
  }
}

// Elimina la sesión guardada
export function cerrarSesion() {
  try {
    localStorage.removeItem(CLAVE);
  } catch (error) {
    console.error(error);
  }
}
