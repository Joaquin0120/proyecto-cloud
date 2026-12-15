// Prueba de carga con k6: sube a VUS usuarios virtuales (por defecto 50) y mantiene la carga.
// Uso: k6 run -e VUS=20 carga.js
// SLA definido: p95 < 500 ms y errores < 1 %.
import http from 'k6/http';
import { check, sleep } from 'k6';

const VUS = Number(__ENV.VUS || 50);

export const options = {
  insecureSkipTLSVerify: true,
  hosts: { 'agro.local': '10.10.10.11' },
  stages: [
    { duration: '30s', target: Math.ceil(VUS / 2) },
    { duration: '60s', target: VUS },
    { duration: '30s', target: 0 },
  ],
  thresholds: {
    http_req_duration: ['p(95)<500'], http_req_failed: ['rate<0.01'],
    // Un umbral por ruta hace que k6 imprima su latencia por separado
    'http_req_duration{ruta:inicio}': ['p(95)<500'], 'http_req_duration{ruta:productos}': ['p(95)<500'],
    'http_req_duration{ruta:analitica}': ['p(95)<500'], 'http_req_duration{ruta:salud}': ['p(95)<500'],
  },
};

const BASE = 'https://agro.local';
const RUTAS = { inicio: '/', productos: '/api/productos?limite=20', analitica: '/api/analitica', salud: '/api/salud' };
const NOMBRES = Object.keys(RUTAS);

export default function () {
  const ruta = NOMBRES[Math.floor(Math.random() * NOMBRES.length)];
  const r = http.get(BASE + RUTAS[ruta], { tags: { ruta } });
  check(r, { 'estado 200': (x) => x.status === 200 });
  sleep(0.2);
}
