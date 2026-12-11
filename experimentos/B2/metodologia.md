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

# B2 · Caída y recuperación del microservicio

Se usa un proyecto Compose local aislado con una réplica de Solicitudes,
PostgreSQL y Nginx. El nombre del proyecto debe comenzar con `mpz-b2-`.
Prepara un archivo de entorno a partir de `.env.example` con credenciales
locales y un puerto libre para el gateway. Desde la raíz, con Node.js 22
o posterior:

```text
docker compose -p mpz-b2-servicio --env-file RUTA_ENV up -d --build --wait gateway resource-service
node experimentos/B2/medir-servicio.mjs mpz-b2-servicio http://127.0.0.1:8080 RUTA_ENV directorio-nuevo
docker compose -p mpz-b2-servicio --env-file RUTA_ENV down --volumes
```

Ajusta la URL al puerto publicado. El último comando retira el proyecto de
pruebas y su volumen de datos sintéticos.

El script crea una solicitud sintética y la consulta por Nginx con JWT.
Verifica HTTP 200 y salud del servicio antes de cada repetición. Envía
`SIGTERM` al PID 1 dentro del contenedor de Solicitudes. Java puede cerrar
ordenadamente. Docker reinicia el contenedor mediante `unless-stopped`,
sin intervención manual. PostgreSQL permanece activo y se comprueba que su
instancia sigue siendo la misma y que su contador de reinicios no cambia.

Los tiempos hasta HTTP 200 y `healthy` se cuentan desde el envío del comando
de señal con un reloj monotónico. La latencia del primer fallo se cuenta
desde el inicio de ese GET. Entre sondeos hay 250 ms de espera, más el
tiempo de inspección de Docker. HTTP 0 indica un fallo de transporte.
Los eventos de Docker permiten comprobar la salida y el arranque del
proceso de forma independiente a los sondeos.
