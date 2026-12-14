let temporizador;

// Crea un elemento con texto plano (no interpreta HTML)
export function crearElemento(etiqueta, clase = "", texto = "") {
  const nodo = document.createElement(etiqueta);
  nodo.className = clase;
  nodo.textContent = texto;
  return nodo;
}

// Crea un botón con su acción
function crearBoton(texto, clase, accion) {
  const boton = crearElemento("button", clase, texto);
  boton.type = "button";
  boton.addEventListener("click", accion);
  return boton;
}

// Muestra un mensaje temporal de éxito o error
export function mostrarMensaje(texto, tipo = "success") {
  const mensaje = document.getElementById("mensaje");
  mensaje.className = `toast ${tipo}`;
  mensaje.textContent = texto;

  clearTimeout(temporizador);
  temporizador = setTimeout(() => {
    mensaje.textContent = "";
  }, 4000);
}

// Construye la tarjeta de un producto; los botones solo aparecen al dueño
function crearTarjeta(producto, esDuenio, { alEditar, alEliminar }) {
  const tarjeta = crearElemento("article", "card");
  tarjeta.append(
    crearElemento("h3", "", producto.nombre),
    crearElemento("p", "", `Agricultor: ${producto.agricultor}`),
    crearElemento("p", "price", `$${Number(producto.precio).toFixed(2)} / ${producto.unidad}`),
    crearElemento("p", "", `Ubicación: ${producto.ubicacion}`),
    crearElemento("p", "", producto.descripcion),
    crearElemento("span", "tag", "Disponible")
  );

  if (esDuenio) {
    const botones = crearElemento("div", "card-actions");
    botones.append(
      crearBoton("Editar", "btn secondary btn-small", () => alEditar(producto)),
      crearBoton("Eliminar", "btn btn-small btn-danger", () => alEliminar(producto))
    );
    tarjeta.append(botones);
  }
  return tarjeta;
}

// Dibuja la lista de productos en pantalla
export function mostrarProductos(productos, esDuenio, acciones) {
  const contenedor = document.getElementById("productosContainer");

  if (!productos.length) {
    contenedor.replaceChildren(crearElemento("p", "", "No hay productos para mostrar."));
    return;
  }
  contenedor.replaceChildren(
    ...productos.map(producto => crearTarjeta(producto, esDuenio(producto), acciones))
  );
}
