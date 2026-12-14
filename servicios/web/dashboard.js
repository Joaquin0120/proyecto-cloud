import { obtenerAnalitica } from "./api.js";
import { crearElemento, mostrarMensaje } from "./ui.js";
import { graficoBarras, graficoLinea, graficoDona, formato } from "./graficos.js";

const porId = id => document.getElementById(id);

const KPIS = [
  { campo: "productos", titulo: "Productos analizados", detalle: "Reales y simulados en el data lake" },
  { campo: "eventos", titulo: "Eventos de uso", detalle: "Vistas, búsquedas e inicios de sesión" },
  { campo: "agricultores", titulo: "Agricultores distintos", detalle: "Con al menos un producto publicado" }
];

// Cada gráfico indica dónde dibujar, qué consulta usar y con qué campos
const GRAFICOS = [
  { id: "graficoTipos", consulta: "eventos_por_tipo", dibujar: graficoBarras, etiqueta: "tipo" },
  { id: "graficoDias", consulta: "trafico_por_dia", dibujar: graficoLinea, etiqueta: "fecha" },
  { id: "graficoHoras", consulta: "trafico_por_hora", dibujar: graficoLinea, etiqueta: "hora" },
  { id: "graficoSinResultados", consulta: "sin_resultados", dibujar: graficoBarras, etiqueta: "termino" },
  { id: "graficoDispositivos", consulta: "dispositivos", dibujar: graficoDona, etiqueta: "dispositivo" },
  { id: "graficoPrecios", consulta: "precio_por_producto", dibujar: graficoBarras, etiqueta: "nombre" },
  { id: "graficoUbicaciones", consulta: "productos_por_ubicacion", dibujar: graficoBarras, etiqueta: "ubicacion" }
];

// Crea la tarjeta de un indicador reutilizando el estilo de las etiquetas de precio
function crearKpi({ campo, titulo, detalle }, resumen) {
  const tarjeta = crearElemento("article", "card");
  tarjeta.append(
    crearElemento("p", "price", formato(resumen[campo])),
    crearElemento("h3", "", titulo),
    crearElemento("p", "", detalle)
  );
  return tarjeta;
}

// Dibuja un gráfico o avisa que no hay datos
function pintarGrafico({ id, consulta, dibujar, etiqueta }, datos) {
  const contenedor = porId(id);
  const filas = datos[consulta];

  if (!filas.length) {
    contenedor.replaceChildren(crearElemento("p", "", "Sin datos para mostrar."));
    return;
  }
  dibujar(contenedor, filas, etiqueta, "total");
}

// Cambia el texto y el estado del botón mientras Athena trabaja
function marcarCargando(cargando) {
  const boton = porId("btnActualizar");
  boton.disabled = cargando;
  boton.textContent = cargando ? "Consultando Athena..." : "Actualizar";
}

// Pide las métricas a la API y dibuja todo el panel
async function cargarPanel() {
  marcarCargando(true);
  try {
    const datos = await obtenerAnalitica();
    porId("kpis").replaceChildren(...KPIS.map(kpi => crearKpi(kpi, datos.resumen[0])));
    GRAFICOS.forEach(grafico => pintarGrafico(grafico, datos));
    porId("generado").textContent = `Datos calculados el ${new Date(datos.generado).toLocaleString("es-EC")}`;
  } catch (error) {
    mostrarMensaje(`No se pudo cargar el panel: ${error.message}`, "error");
  } finally {
    marcarCargando(false);
  }
}

porId("btnActualizar").addEventListener("click", cargarPanel);
cargarPanel();
