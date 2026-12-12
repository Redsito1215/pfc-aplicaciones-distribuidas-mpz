# API de Solicitudes MPZ

El contrato de GA-SUM-03 está en [openapi.yaml](api/openapi.yaml). Las operaciones usan UUID y requieren un JWT firmado con HS256, con emisor `mpz`, audiencia `solicitudes`, sujeto `sub` y fecha de expiración.

| Operación | Ruta | Respuesta |
|---|---|---|
| Crear | `POST /api/solicitudes` | HTTP 201 con `Location` |
| Consultar | `GET /api/solicitudes/{id}` | HTTP 200 |
| Modificar | `PUT /api/solicitudes/{id}` | HTTP 200 |

Se persisten el título y la descripción en PostgreSQL. Se obtiene el propietario del JWT. La lectura y la actualización filtran por propietario e identificador y responden 404 para expedientes ajenos o inexistentes. Las pruebas usan identidades sintéticas y tokens de 15 minutos firmados localmente. La aplicación no expone un endpoint que emita tokens.

Para configurar B3, usar GET con la ruta devuelta en `Location` al crear una solicitud sintética y el JWT del mismo titular. El servicio escucha en el puerto 8002 dentro de Compose. El cliente usa el puerto publicado por el gateway.
