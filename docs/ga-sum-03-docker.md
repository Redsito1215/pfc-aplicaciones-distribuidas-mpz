# Despliegue local de MPZ para GA-SUM-03

Compose define el servicio de solicitudes, su base PostgreSQL con volumen persistente, el gateway Nginx de MPZ y Portainer. El gateway publica el puerto 8080 y Portainer el 9443 en la interfaz local.

## Integración del servicio

El código Maven de MPZ debe quedar en `src/resource-service/`, con `pom.xml` y `src/`. El Dockerfile actual espera `target/resource-service-2.0.0.jar`, el puerto 8002 y `/actuator/health`. Al integrar el servicio, comprobar el nombre del JAR, el puerto, el endpoint de salud y las variables que lee la aplicación. Compose propone `DB_URL`, `DB_USUARIO`, `DB_CONTRASENA` y `JWT_SECRET`.

## Arranque y verificación

1. Copiar `.env.example` a `.env` con `Copy-Item .env.example .env` y sustituir los valores de ejemplo. Mantener `.env` fuera de Git.
2. Ejecutar `docker compose config --quiet` y después `docker compose up --build --wait`.
3. Comprobar `docker compose ps`, abrir `http://localhost:8080/salud` y configurar el administrador de Portainer en `https://localhost:9443`. Portainer usa el socket de Docker y solo se publica localmente.

La prueba de referencia del 9 de diciembre se ejecutó con BCCP. Para medir B1 se debe usar el mismo código de MPZ en la imagen de una etapa y en la multietapa.

## Experimento B1

Con el código de MPZ integrado y `.env` configurado, ejecutar `pwsh -File experimentos/b1.ps1 -Repeticiones 3`. Comprobar primero que ambos Dockerfiles apunten al mismo JAR y al mismo endpoint de salud.

El script usa una copia temporal del código para añadir el mismo comentario antes de cada reconstrucción con caché. Inicia PostgreSQL antes de medir el arranque del servicio. Alterna el orden de las variantes y guarda las mediciones originales en un CSV nuevo en `data/`. El tamaño corresponde a la medida que devuelve `docker image inspect`, en bytes. Los tiempos se registran en milisegundos.

Registrar el sistema operativo, procesador, memoria y versión de Docker. Capturar el tamaño de las dos imágenes durante la sesión y conservar el CSV para el análisis y el archivo de sumas del equipo.
