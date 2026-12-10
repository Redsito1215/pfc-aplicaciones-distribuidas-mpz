# Hipótesis de GA-SUM-03 (escritas antes de medir)

## B1. Multi-stage build

Tamaño: espero que la imagen de varias etapas pese al menos un 50 % menos, porque no lleva Maven, el JDK completo, el código fuente ni las dependencias descargadas en `.m2`.

Tiempo de construcción: sin caché, espero que las dos tarden parecido, porque las dos descargan las mismas dependencias y compilan con Maven. Con caché, después de cambiar una línea del código, espero que las dos sean más rápidas porque no vuelven a descargar las dependencias, gracias a que se copia primero el `pom.xml`.

Tiempo de arranque hasta healthy: espero que sea casi igual en las dos, porque el programa que se ejecuta es el mismo `.jar`.

## B2. Caída de la base de datos y del servicio

Supuesto: el servicio de solicitudes se implementa en Java con Spring Boot y HikariCP.

Creo que si se detiene `bd-solicitudes`, el servicio sigue corriendo, pero cada petición al endpoint de solicitudes se queda esperando una conexión a PostgreSQL. Hikari espera hasta 30 segundos y en nuestro `nginx.conf` vamos a poner `proxy_read_timeout 5s` y convertir los errores 502 y 504 en un 503, así que el cliente recibiría un 503 a los 5 segundos. Como Nginx no tiene disyuntor, cada petición tardaría esos 5 segundos en fallar.

En el healthcheck espero que el contenedor pase a `unhealthy` aunque Java siga vivo, porque el Dockerfile consulta `/actuator/health` y Spring incluye ahí la base de datos. Ese endpoint respondería DOWN con un 503, o tardaría más de los 3 segundos de timeout, y en los dos casos el `wget` falla. Como Docker revisa cada 10 segundos y necesita 5 fallos seguidos, calculo que el estado cambia a `unhealthy` unos 50 segundos después de parar la base. Docker Compose no reinicia contenedores por estar `unhealthy`, así que el servicio seguiría corriendo en ese estado y Nginx le seguiría enviando peticiones, porque `depends_on` con `service_healthy` solo se revisa al arrancar. Cuando la base vuelva, el servicio debería reconectarse solo y pasar a `healthy` en el siguiente chequeo que salga bien.

Si en cambio se mata el servicio, Docker lo vuelve a arrancar casi de inmediato por `restart: unless-stopped`, pero Java y Spring Boot tardan en quedar listos. Calculo que vuelve a responder entre 20 y 30 segundos después y que en `docker ps` aparece como `healthy` unos 40 segundos después. Mientras está caído, Nginx no logra conectarse y devuelve el 503 de inmediato, sin esperar los 5 segundos. La caída se provoca con `kill 1` dentro del contenedor, porque `docker stop` no activa la política de reinicio.

## B3. De 1 a 3 réplicas

Creo que al pasar de 1 a 3 réplicas las solicitudes por segundo suben, pero no al triple, porque las tres réplicas comparten la CPU de la misma máquina y la misma base `bd-solicitudes`. Calculo que suben entre 1,5 y 2 veces y que el p95 baja entre 30 y 50 % con carga alta. Con poca carga casi no debería cambiar, porque una sola réplica ya la aguanta. Nginx reparte entre las réplicas porque resuelve el nombre del servicio con el DNS de Docker cada 5 segundos (`resolver 127.0.0.11 valid=5s`). En nuestro `nginx.conf` no vamos a poner un límite de solicitudes por IP, porque toda la carga sale de una sola máquina y las respuestas 429 taparían la comparación.
