# Bitácora del equipo MPZ

## 30/11/2026 · Preparación local de Melanie

- Se revisaron los aportes publicados de Steven y Angel sin alterar sus archivos individuales.
- Con la autorización de Melanie se tomó como base la E1 de `reyshadow0/isr701-pfc`, versión `20ad03510cb1e1e0d5ba10686ae2edfb8ee14c57`, atribuyendo sus requisitos, C1/C2 y ADR al equipo BCCP. No se copió su autoría a MPZ.
- Se prepararon seis vistas nuevas: contexto de contenedores y cinco C3, con componentes por servicio, bases exclusivas, gateway y mecanismos síncronos/asíncronos.
- Se propusieron ADR-003 (outbox, inbox, deduplicación y recuperación) y ADR-004 (asignación vigente para autorización y controles del gateway). Son propuestas sin aprobación docente y sin implementación.
- Se documentó la cobertura de HU-01–HU-12 y RNF-01–RNF-06. La justificación de gRPC usa cifras reales de PE-U1 de Melanie con sus límites; no se atribuye al PFC un rendimiento aún no medido.
- Apoyo de Codex en revisión de fuentes, diseño, generación de draw.io y PDF, redacción, LaTeX y comprobaciones. Las imágenes se renderizaron para verificar legibilidad; no se presentan como capturas de ejecución de microservicios.
- Se prepararon tres commits locales con la identidad Melanirr. No se publicaron, conforme a la petición de revisión local.
- Quedan pendientes la revisión del equipo, el design review docente de diez minutos, la tabla de retroalimentación real, la aceptación de ADR y confirmar el repositorio de entrega respecto a E1.

## 30/11/2026 · Revisión y autorización de publicación

- Melanie revisó el informe y pidió referencias técnicas IEEE con `biblatex`, atribución de la E1 por separado y una declaración breve de apoyo de Codex (OpenAI, GPT-6). Se actualizó el README con el orden de compilación que incluye Biber.
- El informe recompilado tiene cinco páginas; las cuatro referencias técnicas se verificaron mediante documentación oficial y el CSV original de PE-U1. El diagrama mantiene sus seis vistas.
- Según lo comunicado por Melanie, el 29/11 no tuvo energía eléctrica y el 30/11 seguía sin suministro; pudo conectarse desde otra casa. Se registra esta circunstancia como explicación de la publicación posterior, sin acreditar una fecha de elaboración distinta de la registrada.
- Melanie autorizó publicar con su cuenta Melanirr y las fechas reales. Se integraron los ajustes en el tercer commit todavía local, conservando los commits previos de Angel y Steven sin cambios. La publicación no acredita la revisión docente pendiente.

## 09/12/2026 · Preparación de Docker para GA-SUM-03

- Responsable del bloque: Steven Pozo. Se preparó la configuración de Docker para el servicio de solicitudes con base en la Entrega 2 de BCCP. La guía de prueba registra la revisión de origen.
- Se agregó Portainer. En una copia local de la Entrega 2 de BCCP, docker compose config --quiet y docker compose up --build --wait completaron correctamente. Ocho contenedores con comprobación de salud quedaron saludables y Portainer respondió en /api/status. Queda pendiente la validación con el contrato de FORM-TL-03 y el código integrado en MPZ.
- Se usó asistencia de IA para preparar la configuración y documentar los pasos de prueba.

## 10/12/2026 · Hipótesis, gateway y script de carga

- Presentes: Angel Zambrano (trabajo individual).
- Responsable del bloque: Angel Zambrano. Se escribieron las hipótesis de B1, B2 y B3 antes de medir (docs/hipotesis.md).
- Se configuró Nginx como balanceador: resolver de Docker cada 5 s para repartir entre réplicas, corte a 5 s y errores 502 y 504 devueltos como 503 (gateway/nginx.conf).
- Se preparó el script de carga de B3 con hey en un contenedor con versión fija por digest (experimentos/b3_carga.cmd). La ruta del endpoint queda pendiente hasta que esté el servicio.
- Problema resuelto: el binario de hey para Windows ya no se puede descargar; se usó la imagen de Docker.
- Se usó Claude para revisar las hipótesis y para guiar la configuración de Nginx y el script.
