# Despliegue local de MPZ para GA-SUM-03

Compose levanta el servicio de solicitudes de MPZ, PostgreSQL con volumen persistente, Nginx y Portainer. El Dockerfile compila el servicio con Maven y JDK 21 y deja el JAR en una imagen con JRE 21 y un usuario sin privilegios. El servicio escucha en el puerto interno 8002 y Docker comprueba su estado en `/actuator/health`.

## Arranque desde un clon limpio

Con Docker activo en modo Linux, ejecuta desde PowerShell:

```powershell
git clone https://github.com/Redsito1215/pfc-aplicaciones-distribuidas-mpz.git
Set-Location pfc-aplicaciones-distribuidas-mpz
Copy-Item .env.example .env
```

Edita `.env` para elegir una contraseña de PostgreSQL y un `JWT_SECRET` aleatorio de al menos 32 bytes. Mantén `.env` fuera de Git. Si los puertos locales 8080 o 9443 están ocupados, cambia `GATEWAY_PORT` o `PORTAINER_PORT` en `.env` y usa esos puertos en las comprobaciones.

```powershell
docker compose config --quiet
docker compose up --build --wait
docker compose ps
Invoke-RestMethod http://127.0.0.1:8080/salud
Invoke-RestMethod http://127.0.0.1:8080/actuator/health
```

`/salud` comprueba Nginx y `/actuator/health` comprueba el servicio de solicitudes a través del gateway. Abre https://localhost:9443 para verificar Portainer y configurar su administrador en el primer acceso. El certificado local de Portainer es autofirmado. Para detener el despliegue conservando los datos, ejecuta `docker compose down`.

## Experimento B1

Con `.env` configurado, ejecutar `pwsh -File experimentos/b1.ps1 -Repeticiones 3`. Comprobar primero que ambos Dockerfiles apunten al mismo JAR y al mismo endpoint de salud.

El script usa una copia temporal del código para añadir el mismo comentario antes de cada reconstrucción con caché. Inicia PostgreSQL antes de medir el arranque del servicio. Alterna el orden de las variantes y guarda las mediciones originales en un CSV nuevo en `data/`. El tamaño corresponde a la medida que devuelve `docker image inspect`, en bytes. Los tiempos se registran en milisegundos.

Registrar el sistema operativo, procesador, memoria y versión de Docker. Capturar el tamaño de las dos imágenes durante la sesión y conservar el CSV para el análisis y el archivo de sumas del equipo.
