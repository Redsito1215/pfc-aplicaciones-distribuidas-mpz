# Base autorizada para FORM-TL-02

El 30/11/2026 Melanie confirmó que la base de este taller es el sistema de pre-sustentaciones de [reyshadow0/isr701-pfc](https://github.com/reyshadow0/isr701-pfc). Steven participa allí en el equipo BCCP. La propuesta MPZ de este repositorio toma esa base con atribución; no presenta sus diagramas, levantamiento ni implementación como creaciones de MPZ.

Versión consultada: `20ad03510cb1e1e0d5ba10686ae2edfb8ee14c57`.

Enlaces fijados a esa versión:

- [Requisitos HU-01–HU-12 y RNF-01–RNF-06](https://github.com/reyshadow0/isr701-pfc/blob/20ad03510cb1e1e0d5ba10686ae2edfb8ee14c57/docs/secciones/05-requisitos.tex).
- [C1 editable](https://github.com/reyshadow0/isr701-pfc/blob/20ad03510cb1e1e0d5ba10686ae2edfb8ee14c57/docs/diagramas/c4-nivel1-contexto.drawio) y [PDF](https://github.com/reyshadow0/isr701-pfc/blob/20ad03510cb1e1e0d5ba10686ae2edfb8ee14c57/docs/diagramas/c4-nivel1-contexto.pdf).
- [C2 editable](https://github.com/reyshadow0/isr701-pfc/blob/20ad03510cb1e1e0d5ba10686ae2edfb8ee14c57/docs/diagramas/c4-nivel2-contenedores.drawio) y [PDF](https://github.com/reyshadow0/isr701-pfc/blob/20ad03510cb1e1e0d5ba10686ae2edfb8ee14c57/docs/diagramas/c4-nivel2-contenedores.pdf).
- [Contrato solicitudes.proto](https://github.com/reyshadow0/isr701-pfc/blob/20ad03510cb1e1e0d5ba10686ae2edfb8ee14c57/src/proto/solicitudes.proto).
- [ADR-001](https://github.com/reyshadow0/isr701-pfc/blob/20ad03510cb1e1e0d5ba10686ae2edfb8ee14c57/docs/adr/ADR-001-estilo-arquitectura.md) y [ADR-002](https://github.com/reyshadow0/isr701-pfc/blob/20ad03510cb1e1e0d5ba10686ae2edfb8ee14c57/docs/adr/ADR-002-mecanismo-comunicacion.md).

El aporte existente de Steven (`steven-form-tl-02.tex`) mantiene sus endpoints como propuestas. Solo `ConsultarSolicitud` está respaldado por el contrato de E1. Los componentes, outbox/inbox, la validación de asignación vigente y los límites del gateway se diseñan aquí; no se declaran implementados o medidos.

Pendiente externo: confirmar con el docente que acepta este repositorio MPZ como ubicación del taller, dado que la consigna indica utilizar el mismo repositorio de E1. Los enlaces conservan la trazabilidad, pero no equivalen a esa confirmación.
