# Cobertura de los requisitos de la E1

Base autorizada y versión: `docs/base-e1.md`. La siguiente asignación es una revisión del diseño, no evidencia de implementación.

| HU | Propietario de la operación | Colaboración / criterio que se debe probar |
|---|---|---|
| 01 Registrar solicitud | Solicitudes | Usuarios autentica; ID, fecha y estado inicial; rechazar anónimo. |
| 02 Entregar informe | Solicitudes | MinIO privado; PDF hasta 20 MB; fecha y versión. |
| 03 Reporte URKUND | Solicitudes | Guardar PDF y porcentaje; advertir >20 %; no marcar listo sin reporte. |
| 04 Consultar estado | Solicitudes | Solo solicitudes del estudiante y fecha de actualización. |
| 05 Revisar solicitudes | Solicitudes | Listado del coordinador, filtros por periodo y estado; tutor por proyección. |
| 06 Asignaciones | Cronograma | Presidente y dos miembros; historial de responsable y valores anteriores/nuevos. |
| 07 Expedientes asignados | Solicitudes | Cronograma valida asignación vigente por RPC propuesto (ADR-004); no leer su BD. |
| 08 Evaluación | Evaluación y actas | Docente y expediente, nota obligatoria, observaciones y auditoría. |
| 09 Acta | Evaluación y actas | Tres evaluaciones vigentes en su propia transacción y notas permanentes. |
| 10 Corrección | Solicitudes | Nueva versión vinculada a observaciones; no borrar la anterior. |
| 11 Avisos | Notificaciones | Consumir eventos; no adjuntar documentos ni calificaciones. |
| 12 Reportes | Solicitudes | Conteo por periodo/estado; registrar fecha de generación. |

Usuarios soporta transversalmente HU-01/04/07/08; no se inventa una HU nueva para justificar el servicio. Cronograma es dueño de las asignaciones y Evaluación de las notas/actas. La separación conserva motivos de cambio distintos; dividir documentos de Solicitudes o actas de Evaluación añadiría consistencia distribuida a agregados que cambian juntos.

## RNF y decisiones

| RNF | Decisión y verificación pendiente |
|---|---|
| 01 | Solo Solicitudes administra PDF en MinIO; validar hasta 20 MB, 12 estudiantes y tres archivos: 720 MB más actas. Prueba de carga/recuperación de objetos pendiente. |
| 02 | Deadline 5 s, fail closed, outbox/inbox y recuperación; metas 99,5 % mensual y hasta 60 min de interrupción crítica no demostradas por el diseño. |
| 03 | Angular adaptable en escritorio y móvil detrás del mismo gateway; no se afirma que exista una app móvil nativa. |
| 04 | Actas y notas no se borran por limpieza; transacción local en Evaluación. Retención de los demás documentos aún pendiente en E1. |
| 05 | Objetivo 30 usuarios, cero errores por saturación; rate limit propuesto ajustable mediante prueba. |
| 06 | JWT, autorización por expediente, asignación vigente, bases privadas y control de suscripciones. Probar dos tribunales y dos expedientes. |

## Uso acotado de PE-U1

La [sesión real de Melanie](https://github.com/iMouraad/PE-U1-MPZ/blob/af75f2a2437c0312aa3808d98eb222bb9b7e35df/analysis/resultados-finales-2026-11-22/melanie/resumen.csv) dio, con 100 bytes secuenciales en loopback, medianas de 0,0901 ms en sockets y 1,28585 ms en gRPC. No se afirma que gRPC fuera más rápido. Se propone por contrato tipado, plazos y errores explícitos, de acuerdo con el ADR-002 base. Esas mediciones no prueban los tiempos del PFC ni el objetivo de 30 usuarios y no se mezclan con las cifras de otra máquina citadas por E1.
