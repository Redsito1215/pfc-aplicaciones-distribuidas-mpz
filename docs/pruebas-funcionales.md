# Pruebas funcionales de Solicitudes

1. Levantar el entorno según [despliegue local](ga-sum-03-docker.md).
2. Importar [la colección](api/postman/collection.json) y [el entorno](api/postman/environment.json). Ajustar `baseUrl` al puerto publicado.
3. Generar dos JWT de prueba con Node.js 22 o posterior desde la raíz del repositorio. Para `jwt`, ejecutar `node docs/api/postman/token-local.mjs estudiante-prueba`. Para `jwtOtro`, ejecutar `node docs/api/postman/token-local.mjs otro-estudiante`. Pegar los valores en el entorno local de Postman.
4. Ejecutar la colección en orden. El POST guarda en una variable el identificador usado por las siguientes peticiones. Newman también puede ejecutar la colección con el mismo entorno.

Se comprueba el alta 201, consulta y modificación 200, persistencia del cambio, rechazo 401 sin token en los tres endpoints y con un token inválido, 404 para recursos ajenos e inexistentes y 400 para datos inválidos. Los tokens se generan con el secreto de un despliegue local de pruebas y se mantienen fuera del repositorio.

El 10 de diciembre de 2026 se ejecutó la colección completa con Newman 6.2.2 a través del gateway de Docker Compose. Pasaron 12 solicitudes y 16 comprobaciones, sin fallos. Se validó el documento OpenAPI 3.0.3 con Swagger Parser 12.1.0.
