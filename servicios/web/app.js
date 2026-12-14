import {
  registrarUsuario, iniciarSesion, listarProductos,
  crearProducto, actualizarProducto, eliminarProducto
} from "./api.js";
import { obtenerSesion, guardarSesion, cerrarSesion } from "./sesion.js";
import { mostrarMensaje, mostrarProductos } from "./ui.js";

const CAMPOS_PRODUCTO = ["nombre", "precio", "unidad", "ubicacion", "descripcion"];
const porId = id => document.getElementById(id);
const modal = porId("modalAuth");

let productos = [];
let siguiente = null;
let idEditando = null;

// Indica si el producto pertenece al agricultor con sesión activa (el servidor lo vuelve a verificar)
function esDuenio(producto) {
  const usuario = obtenerSesion();
  return usuario?.rol === "agricultor" && Boolean(producto.agricultor_id) && usuario.id === producto.agricultor_id;
}

// Filtra por el texto del buscador y dibuja la lista
function pintarProductos() {
  const texto = porId("buscador").value.trim().toLowerCase();
  const filtrados = productos.filter(producto =>
    [producto.nombre, producto.agricultor, producto.ubicacion]
      .some(campo => String(campo).toLowerCase().includes(texto))
  );
  mostrarProductos(filtrados, esDuenio, { alEditar: editarProducto, alEliminar: borrarProducto });
  porId("btnMas").hidden = !siguiente;
}

// Consulta una página de productos; con "añadir" la suma a las ya cargadas
async function cargarProductos(añadir = false) {
  try {
    const pagina = await listarProductos(añadir ? siguiente : null);
    productos = añadir ? [...productos, ...pagina.items] : pagina.items;
    siguiente = pagina.siguiente;
    pintarProductos();
  } catch (error) {
    mostrarMensaje(`No se pudieron cargar los productos: ${error.message}`, "error");
  }
}

// Muestra u oculta elementos según la sesión y el rol
function actualizarSesionUI() {
  const usuario = obtenerSesion();
  const esAgricultor = usuario?.rol === "agricultor";

  porId("usuarioActual").textContent = usuario ? `Hola, ${usuario.nombre}` : "";
  porId("btnAcceso").hidden = Boolean(usuario);
  porId("btnVender").hidden = Boolean(usuario);
  porId("btnSalir").hidden = !usuario;
  porId("publicar").hidden = !esAgricultor;
  porId("navPublicar").hidden = !esAgricultor;
  pintarProductos();
}

// ---------- Formulario de productos ----------

// Devuelve el formulario de productos a su estado de "publicar"
function limpiarFormulario() {
  porId("productoForm").reset();
  idEditando = null;
  porId("tituloForm").textContent = "Publicar producto agrícola";
  porId("btnGuardar").textContent = "Publicar producto";
  porId("btnCancelar").hidden = true;
}

// Lee el formulario como producto del agricultor con sesión
function leerFormularioProducto() {
  const producto = {};
  CAMPOS_PRODUCTO.forEach(campo => {
    producto[campo] = porId(campo).value;
  });
  producto.precio = Number(producto.precio);
  return producto;
}

// Carga un producto en el formulario para editarlo
function editarProducto(producto) {
  idEditando = producto.id;
  CAMPOS_PRODUCTO.forEach(campo => {
    porId(campo).value = producto[campo];
  });
  porId("tituloForm").textContent = "Editar producto";
  porId("btnGuardar").textContent = "Guardar cambios";
  porId("btnCancelar").hidden = false;
  porId("publicar").scrollIntoView({ behavior: "smooth" });
}

// Crea o actualiza el producto según el modo del formulario
async function guardarProducto(event) {
  event.preventDefault();
  const datos = leerFormularioProducto();
  const mensajeExito = idEditando ? "Producto actualizado." : "Producto publicado.";

  try {
    if (idEditando) await actualizarProducto(idEditando, datos);
    else await crearProducto(datos);
    limpiarFormulario();
    mostrarMensaje(mensajeExito);
    cargarProductos();
  } catch (error) {
    mostrarMensaje(`No se pudo guardar: ${error.message}`, "error");
    actualizarSesionUI();
  }
}

// Elimina un producto tras confirmar
async function borrarProducto(producto) {
  if (!confirm(`¿Eliminar "${producto.nombre}"?`)) return;

  try {
    await eliminarProducto(producto.id);
    mostrarMensaje("Producto eliminado.");
    cargarProductos();
  } catch (error) {
    mostrarMensaje(`No se pudo eliminar: ${error.message}`, "error");
    actualizarSesionUI();
  }
}

// ---------- Registro e inicio de sesión ----------

// Abre el modal mostrando el panel "login" o "registro"
function abrirModal(panel) {
  porId("formLogin").hidden = panel !== "login";
  porId("formRegistro").hidden = panel !== "registro";
  porId("errorAuth").textContent = "";
  if (!modal.open) modal.showModal();
}

// Lee los campos de un formulario como objeto
const leerForm = form => Object.fromEntries(new FormData(form));

// Inicia sesión, guarda al usuario y actualiza la pantalla
async function iniciar(credenciales) {
  const { mensaje, ...usuario } = await iniciarSesion(credenciales);
  guardarSesion(usuario);
  modal.close();
  actualizarSesionUI();
  mostrarMensaje(`Bienvenido, ${usuario.nombre}.`);
}

// Ejecuta una acción de autenticación y muestra el error dentro del modal
async function ejecutarAuth(accion) {
  try {
    await accion();
  } catch (error) {
    porId("errorAuth").textContent = error.message;
  }
}

const enviarLogin = event => {
  event.preventDefault();
  ejecutarAuth(() => iniciar(leerForm(event.target)));
};

const enviarRegistro = event => {
  event.preventDefault();
  const datos = leerForm(event.target);
  ejecutarAuth(async () => {
    await registrarUsuario(datos);
    await iniciar({ correo: datos.correo, password: datos.password });
  });
};

// Cierra la sesión y deja la pantalla en modo visitante
function salir() {
  cerrarSesion();
  limpiarFormulario();
  actualizarSesionUI();
}

// ---------- Inicio ----------

porId("btnAcceso").addEventListener("click", () => abrirModal("login"));
porId("btnVender").addEventListener("click", () => abrirModal("registro"));
porId("tabLogin").addEventListener("click", () => abrirModal("login"));
porId("tabRegistro").addEventListener("click", () => abrirModal("registro"));
porId("btnCerrarModal").addEventListener("click", () => modal.close());
porId("formLogin").addEventListener("submit", enviarLogin);
porId("formRegistro").addEventListener("submit", enviarRegistro);
porId("btnSalir").addEventListener("click", salir);
porId("productoForm").addEventListener("submit", guardarProducto);
porId("btnCancelar").addEventListener("click", limpiarFormulario);
porId("buscador").addEventListener("input", pintarProductos);
porId("btnMas").addEventListener("click", () => cargarProductos(true));

actualizarSesionUI();
cargarProductos();
