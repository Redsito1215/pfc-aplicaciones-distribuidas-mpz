# B2 · Resultados de recuperación

## Caída de PostgreSQL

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

[Resultados CSV](../../data/b2/resultados.csv) · [Sondeos HTTP y salud](../../data/b2/sondeos.csv) · [Logs con marcas UTC](evidencias/docker.log) · [Metodología](metodologia.md)

## Caída del proceso de Solicitudes

Medición del 11 de diciembre de 2026 con una réplica y PostgreSQL activo.
Se envió `SIGTERM` al PID 1 de Java desde el contenedor. La recuperación
se contó desde el envío de la orden. La latencia inicial se midió desde
el inicio del primer GET fallido.

| Repetición | Primer HTTP | Latencia (ms) | Hasta HTTP 200 (s) | Hasta `healthy` (s) | Reinicios del servicio |
|---|---|---|---|---|---|
| 1 | 503 | 11 | 14,166 | 17,031 | 1 |
| 2 | 503 | 8 | 13,414 | 17,027 | 1 |
| 3 | 503 | 8 | 14,008 | 16,865 | 1 |
| 4 | 503 | 10 | 13,412 | 16,719 | 1 |
| 5 | 503 | 7 | 13,627 | 16,884 | 1 |
| Media | — | 8,8 | 13,725 | 16,905 | 1 |

Los eventos de Docker registraron cinco salidas con código 143, seguidas
de un arranque en 440 a 500 ms. PostgreSQL permaneció activo sin reinicios.
Se observó un HTTP 503 rápido y reinicio automático en las cinco pruebas.
La recuperación HTTP llegó en 13,412 a 14,166 s, frente a los 20 a 30 s
previstos. La salud se observó en 16,719 a 17,031 s, frente a los 40 s
estimados. Son tiempos observados mediante sondeo y corresponden a la
terminación ordenada de Java con una sola réplica.

- [Resultados CSV](../../data/b2/servicio/resultados.csv) y [sondeos HTTP y salud](../../data/b2/servicio/sondeos.csv).
- [Eventos de Docker](evidencias/servicio/eventos.ndjson) y [logs del gateway y del servicio](evidencias/servicio/docker.log).
- [Entorno](evidencias/servicio/entorno.json) y [metodología](metodologia.md#b2--caída-y-recuperación-del-microservicio).
