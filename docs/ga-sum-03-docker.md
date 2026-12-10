# Configuración local de Steven para GA-SUM-03

La configuración adapta la Entrega 2 de [BCCP](https://github.com/reyshadow0/isr701-pfc) como base provisional, en el commit `8ae62c5ebf5fbc2d2995b311275403bca677ad00`. Conserva Nginx, autenticación, notificaciones y RabbitMQ porque el servicio principal de solicitudes depende de ese entorno. Agrega Portainer al despliegue local. El Dockerfile conserva Maven y Java 21, el usuario sin privilegios y la comprobación de salud en el puerto 8002.

## Probar con la Entrega 2

1. Clona la Entrega 2 de BCCP en una carpeta de prueba. Copia allí `docker-compose.yml`, `.env.example`, `src/resource-service/Dockerfile` y `src/resource-service/.dockerignore` respetando sus rutas. Integra las reglas de `.gitignore` en el archivo existente.
2. Desde la raíz, crea el archivo local con `Copy-Item .env.example .env` y cambia los valores de ejemplo. Mantén `.env` fuera de Git. En esta base, el servicio valida JWT mediante las claves públicas de auth-service.
3. Ejecuta `docker compose config --quiet`, luego `docker compose up --build -d` y `docker compose ps`. El gateway queda en `http://localhost:8080`; Portainer, en `https://localhost:9443`. En Portainer configura el administrador y selecciona el entorno local.
4. Cuando el equipo confirme la implementación que usará MPZ, integra los archivos en su rama y ajusta las rutas o variables que difieran. Confirma con Melanie el contrato antes de validar Postman.

Portainer usa el socket del motor Docker y queda accesible desde el equipo local.
