# B2 · Resultados de recuperación de PostgreSQL

Medición del 10 de diciembre de 2026. Una réplica de Solicitudes, PostgreSQL 16 y Nginx 1.28. El host usó Windows 11, AMD Ryzen 7 5700U y Docker Desktop con motor Linux 29.9.3. Compose 5.7.0 y Node.js 26.1.0. El motor reportó 16 CPU lógicas y 7,43 GiB de RAM disponibles.

| Repetición | HTTP inicial durante caída | Latencia (s) | Hasta `unhealthy` (s) | Hasta HTTP 200 (s) | Hasta `healthy` (s) |
|---|---|---|---|---|---|
| 1 | 503 | 5,010 | 61,157 | 4,202 | 5,699 |
| 2 | 503 | 5,008 | 66,812 | 8,447 | 8,647 |
| 3 | 503 | 5,008 | 66,753 | 8,497 | 8,644 |
| 4 | 503 | 5,006 | 66,845 | 8,411 | 8,557 |
| 5 | 503 | 5,006 | 67,380 | 7,932 | 8,148 |

El gateway devolvió inicialmente HTTP 503 en las cinco repeticiones, entre 5,006 y 5,010 s. Tras ordenar el arranque de PostgreSQL, la API recuperó HTTP 200 en promedio en 7,498 s (mínimo 4,202 s, máximo 8,497 s). El estado `healthy` se observó entre 5,699 y 8,647 s después de la misma orden. El contador de reinicios del microservicio no cambió y no hubo reinicio manual.

La medición respalda la hipótesis de recuperación automática y la predicción del HTTP 503 cercano a 5 s. Se observó `unhealthy` entre 61,157 y 67,380 s después de confirmar la detención de PostgreSQL, por encima de los 50 s previstos. Las marcas de estado dependen del intervalo del healthcheck y del momento del sondeo. Se midió la recuperación con una solicitud sintética y una réplica.

[Resultados CSV](evidencias/resultados.csv) · [Sondeos HTTP y salud](evidencias/sondeos.csv) · [Logs con marcas UTC](evidencias/docker.log) · [Metodología](metodologia.md)
