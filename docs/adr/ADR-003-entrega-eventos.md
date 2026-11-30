# ADR-003: publicación fiable y consumo idempotente

- Estado: **Propuesto para revisión del equipo y del docente**.
- Fecha: 30/11/2026.
- Preparación: Melanie Muñoz con apoyo de Codex.
- Base: ADR-001 y ADR-002 de E1, enlazados en `docs/base-e1.md`.

## Problema

Una escritura PostgreSQL seguida de una publicación RabbitMQ puede fallar entre ambas acciones. Confirmar la transacción de negocio no implica que el evento se haya entregado. Reintentar también puede producir duplicados. RNF-02 exige recuperabilidad y HU-11 exige avisar de cambios sin bloquear el trámite.

## Alternativas

1. Publicar después de guardar sin registro intermedio: simple, pero puede perder el aviso.
2. Transacción distribuida entre base y broker: añade coordinación y acoplamiento operativo.
3. Outbox local y entrega al menos una vez: mantiene dato y evento en una sola transacción local; exige relay, deduplicación y monitoreo.

## Propuesta

Elegir 3. En Cronograma, Solicitudes y Evaluación, registrar la modificación de negocio y su outbox en **su propia base**. Un relay publica mensajes persistentes en colas durables usando publisher confirms; solo marca la fila enviada al recibir confirmación. Reintenta si falla; tras una confirmación perdida puede volver a publicar.

Formato propuesto: `event_id`, `event_type`, `schema_version`, `aggregate_id`, `aggregate_version`, `occurred_at`, `correlation_id` y datos mínimos. Nunca incluir contraseñas, documentos ni notas en los avisos. Los destinatarios se resuelven desde identidad y asignación autorizadas; no se consultan bases ajenas. Definir el contrato de destinatarios antes de implementar HU-11.

Cada consumidor conserva una inbox con unicidad por `(consumer, event_id)`. Aplica el cambio local y registra ese identificador en la misma transacción; emite ACK después del commit. Un duplicado ya procesado no repite el efecto. Para proyecciones de una asignación se rechazan versiones antiguas y se detectan huecos para reconciliar con el propietario. No se presupone un orden global de eventos.

Propuesta inicial de operación: reintentos con espera creciente, máximo cinco antes de DLQ y alerta. El número es una política de diseño por validar con pruebas; no un valor fijado por E1. La caída del broker acumula outbox y exige vigilar antigüedad y volumen. Una cola durable en un solo nodo no garantiza disponibilidad ni sustituye respaldos.

## Consecuencias y pruebas pendientes

No se promete exactamente una vez. El envío SMTP puede duplicarse si el proveedor aceptó el correo y la confirmación se perdió; usar clave de idempotencia del proveedor si existe y documentar el límite. Probar: broker caído tras commit, duplicado, entrega fuera de orden, consumidor reiniciado tras commit y antes de ACK, recuperación y DLQ. El estado de la notificación puede retrasarse sin perder la operación de negocio.

Fuente técnica: https://www.rabbitmq.com/docs/reliability
