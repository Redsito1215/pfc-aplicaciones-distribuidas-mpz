# ADR-004: autorización vigente de expedientes y entrada única

- Estado: **Propuesto; no implementado ni aprobado por el docente**.
- Fecha: 30/11/2026.
- Preparación: Melanie Muñoz con apoyo de Codex.

## Contexto y alternativas

HU-07 y RNF-06 exigen que un tribunal no lea expedientes ajenos. La proyección de `FechaAsignada` sirve para listados, pero puede estar atrasada tras revocar una asignación. Validar únicamente el rol del JWT en el gateway no demuestra pertenencia al tribunal del expediente.

Se compararon: (a) confiar solo en la proyección local, con ventana de autorización obsoleta; (b) leer directamente la base de Cronograma, que rompe su propiedad; (c) consultar al servicio propietario antes de una lectura protegida. Se propone (c), aunque introduce dependencia de disponibilidad.

## Propuesta

- Gateway como única entrada del navegador de escritorio y móvil: REST/HTTPS, rutas explícitas, validación de firma/emisor/audiencia/caducidad JWT y rate limiting. Usuarios es el emisor del JWT; la ruta de login es pública pero está limitada. Cada servicio vuelve a validar identidad y permisos de recurso.
- Antes de descargar o abrir un expediente como tribunal, el gestor de Solicitudes consulta a Cronograma mediante **gRPC síncrono propuesto** `ConsultarAsignacion`. Su contrato aún debe definirse. Recibe el expediente y la identidad autenticada propagada, y responde si está actualmente asignada y la versión. No confiar en un usuario arbitrario enviado por el navegador.
- Si Cronograma no responde o la asignación no es válida, denegar temporalmente el acceso protegido; no usar la última copia como autorización. Esto evita servir con una asignación antigua después de una revocación ya confirmada por el propietario. La atomicidad entre una revocación concurrente y una descarga ya autorizada no queda garantizada: definir esa política y probarla en PE-U2.
- Evaluación mantiene `ConsultarSolicitud`, del contrato E1. No modifica sus cinco campos ni declara que incluya un indicador de autorización. Antes de abrir la rúbrica exige documentos vigentes; si Solicitudes falla, no abre una nueva rúbrica digital. La contingencia manual es la de E1.
- Configurar deadline total de cinco segundos, propagando el presupuesto restante entre llamadas. Evitar reintentos automáticos de escrituras y no multiplicar plazos. En llamadas de solo lectura, todo reintento debe respetar el mismo presupuesto.
- Rate limit inicial propuesto: 60 solicitudes/minuto por identidad y 5 intentos de login/minuto por origen, respuesta 429 con `Retry-After`. Debe validarse o ajustarse con RNF-05 (30 usuarios simultáneos); no es una cifra obtenida en pruebas. Carga de archivo limitada a 20 MB de PDF más sobrecarga HTTP, con validación del contenido también en Solicitudes.
- No exponer PostgreSQL, RabbitMQ ni MinIO directamente al cliente. Credenciales por servicio y bucket privado administrado solo por Solicitudes. STOMP/WSS entra por el gateway, con suscripciones por destinatario autorizado.

## Consecuencias

La confidencialidad prima sobre disponibilidad en esa lectura. Un Cronograma caído bloquea acceso de tribunal aunque la copia local exista. Probar dos expedientes y dos tribunales, JWT alterado/caducado, revocación, acceso por URL directa, suscripción web ajena, 429 y timeout. Un gateway único sigue siendo punto único de falla; medir recuperación para RNF-02 y decidir redundancia en E3. No se declara cumplido el 99,5 % ni el máximo de 60 minutos sin pruebas.

Fuentes: contrato E1 y HU-07/RNF-06 enlazados en `docs/base-e1.md`; https://grpc.io/docs/guides/deadlines/
