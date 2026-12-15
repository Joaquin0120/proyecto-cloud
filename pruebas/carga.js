// Prueba de carga con k6: sube de 0 a 50 usuarios virtuales y mantiene la carga.
// SLA definido: p95 < 500 ms y errores < 1 %.
import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  insecureSkipTLSVerify: true,
  hosts: { 'agro.local': '10.10.10.11' },
  stages: [
    { duration: '30s', target: 25 },
    { duration: '60s', target: 50 },
    { duration: '30s', target: 0 },
  ],
  thresholds: { http_req_duration: ['p(95)<500'], http_req_failed: ['rate<0.01'] },
};

const BASE = 'https://agro.local';
const RUTAS = ['/', '/api/productos?limite=20', '/api/analitica', '/api/salud'];

export default function () {
  const r = http.get(BASE + RUTAS[Math.floor(Math.random() * RUTAS.length)]);
  check(r, { 'estado 200': (x) => x.status === 200 });
  sleep(0.2);
}
