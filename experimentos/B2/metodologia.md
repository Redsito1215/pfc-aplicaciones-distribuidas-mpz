# B2 · Caída y recuperación de PostgreSQL

## Hipótesis

El servicio se mantiene en ejecución mientras PostgreSQL está caído y vuelve a atender consultas sin reinicio manual. La [hipótesis registrada por el equipo](../../docs/hipotesis.md) estima HTTP 503 cerca de 5 s a través de Nginx y una transición a `unhealthy` alrededor de los 50 s.

## Procedimiento

Levantar un proyecto Compose local de pruebas con una réplica de `resource-service`, `bd-solicitudes` y `gateway`. Con Node.js 22 o posterior, desde la raíz del repositorio:

```text
node experimentos/B2/medir.mjs mpz-ga-sum-03 http://127.0.0.1:8080 directorio-nuevo
```

El script crea una solicitud sintética y hace cinco repeticiones sobre esa misma solicitud autenticada. Antes de cada caída exige HTTP 200 y estado `healthy`. Detiene solo la base de datos, sondea la API aproximadamente un segundo después de cada respuesta y espera el estado `unhealthy`. Después ejecuta `docker compose start bd-solicitudes`. El servicio sigue recibiendo solicitudes y se registra su contador de reinicios.

La recuperación de la API se mide desde justo antes de lanzar el comando de restablecimiento hasta el primer HTTP 200. También se mide hasta observar `healthy`. Los tiempos se obtienen de un reloj monotónico y las marcas UTC sirven para correlacionar los CSV con los logs. Un fallo de transporte se representa como HTTP 0. Cada fase tiene un límite de 95 s, más el tiempo del último sondeo.
