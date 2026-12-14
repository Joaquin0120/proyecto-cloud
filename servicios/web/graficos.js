import { crearElemento } from "./ui.js";

const COLORES = ["var(--remolacha)", "var(--zanahoria)", "var(--hoja)", "var(--lima)"];
const SVG = "http://www.w3.org/2000/svg";

export const formato = numero => Number(numero).toLocaleString("es-EC");

// Crea un nodo SVG con sus atributos
function nodoSvg(etiqueta, atributos) {
  const nodo = document.createElementNS(SVG, etiqueta);
  Object.entries(atributos).forEach(([nombre, valor]) => nodo.setAttribute(nombre, valor));
  return nodo;
}

// Barras horizontales: el largo de cada barra es proporcional a su valor
export function graficoBarras(contenedor, filas, campoEtiqueta, campoValor) {
  const maximo = Math.max(...filas.map(fila => fila[campoValor]), 1);

  contenedor.replaceChildren(...filas.map((fila, indice) => {
    const relleno = crearElemento("div", "barra-relleno");
    relleno.style.width = `${(fila[campoValor] / maximo) * 100}%`;
    relleno.style.background = COLORES[indice % COLORES.length];

    const pista = crearElemento("div", "barra-pista");
    pista.append(relleno);

    const barra = crearElemento("div", "barra");
    barra.append(
      crearElemento("span", "barra-etiqueta", fila[campoEtiqueta]),
      pista,
      crearElemento("span", "barra-valor", formato(fila[campoValor]))
    );
    return barra;
  }));
}

// Línea con área: un punto por fila, ordenado como llegan los datos
export function graficoLinea(contenedor, filas, campoEtiqueta, campoValor) {
  const ancho = 600;
  const alto = 220;
  const margen = 16;
  const maximo = Math.max(...filas.map(fila => fila[campoValor]), 1);
  const paso = (ancho - margen * 2) / Math.max(filas.length - 1, 1);

  const puntos = filas.map((fila, indice) => [
    margen + indice * paso,
    alto - margen - (fila[campoValor] / maximo) * (alto - margen * 2)
  ]);
  const trazo = puntos.map(punto => punto.join(",")).join(" ");
  const base = alto - margen;

  const svg = nodoSvg("svg", { viewBox: `0 0 ${ancho} ${alto}`, role: "img" });
  svg.append(
    nodoSvg("polygon", { class: "linea-area", points: `${margen},${base} ${trazo} ${ancho - margen},${base}` }),
    nodoSvg("polyline", { class: "linea-trazo", points: trazo })
  );

  const ejes = crearElemento("div", "linea-ejes");
  ejes.append(
    crearElemento("span", "", filas[0][campoEtiqueta]),
    crearElemento("span", "", `Máximo: ${formato(maximo)}`),
    crearElemento("span", "", filas[filas.length - 1][campoEtiqueta])
  );

  const grafico = crearElemento("div", "linea");
  grafico.append(svg, ejes);
  contenedor.replaceChildren(grafico);
}

// Dona: cada categoría ocupa un tramo proporcional, con su leyenda
export function graficoDona(contenedor, filas, campoEtiqueta, campoValor) {
  const total = filas.reduce((suma, fila) => suma + fila[campoValor], 0) || 1;
  let acumulado = 0;

  const tramos = filas.map((fila, indice) => {
    const inicio = acumulado;
    acumulado += (fila[campoValor] / total) * 100;
    return `${COLORES[indice % COLORES.length]} ${inicio}% ${acumulado}%`;
  });

  const dona = crearElemento("div", "dona");
  dona.style.background = `conic-gradient(${tramos.join(", ")})`;

  const leyenda = crearElemento("ul", "leyenda");
  leyenda.append(...filas.map((fila, indice) => {
    const porcentaje = Math.round((fila[campoValor] / total) * 100);
    const item = crearElemento("li", "", `${fila[campoEtiqueta]}: ${porcentaje}%`);
    item.style.setProperty("--color", COLORES[indice % COLORES.length]);
    return item;
  }));

  const grafico = crearElemento("div", "dona-contenedor");
  grafico.append(dona, leyenda);
  contenedor.replaceChildren(grafico);
}
