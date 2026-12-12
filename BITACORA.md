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

- Responsable del bloque: Steven Pozo. Se preparó una configuración provisional de Docker y se probó en una copia local de BCCP. Esa prueba corresponde al despliegue de referencia. La validación de MPZ se hará con su implementación propia.
- Se usó asistencia de IA para preparar la configuración y documentar los pasos de prueba.

## 10/12/2026 · Hipótesis, gateway y script de carga

- Presentes: Angel Zambrano (trabajo individual).
- Responsable del bloque: Angel Zambrano. Se escribieron las hipótesis de B1, B2 y B3 antes de medir (docs/hipotesis.md).
- Se configuró Nginx como balanceador: resolver de Docker cada 5 s para repartir entre réplicas, corte a 5 s y errores 502 y 504 devueltos como 503 (gateway/nginx.conf).
- Se preparó el script de carga de B3 con hey en un contenedor con versión fija por digest (experimentos/b3_carga.cmd). La ruta del endpoint queda pendiente hasta que esté el servicio.
- Problema resuelto: el binario de hey para Windows ya no se puede descargar; se usó la imagen de Docker.
- Se usó Claude para revisar las hipótesis y para guiar la configuración de Nginx y el script.

## 10/12/2026 · Ajuste del despliegue de MPZ

- Responsable del bloque: Steven Pozo. Tras confirmarse que la práctica usará la implementación de MPZ, se ajustó Compose a un servicio de solicitudes, PostgreSQL, el gateway Nginx de MPZ y Portainer. Se retiraron los servicios y las variables específicos de BCCP.
- Se comprobó la configuración de Compose y se prepararon el Dockerfile de una etapa y el script de B1. La ejecución y los datos quedan pendientes de integrar el código propio del servicio y confirmar su configuración.
- Se usó asistencia de IA para ajustar y verificar la configuración.

## 10/12/2026 · API de Solicitudes y experimento B2

- Responsable del bloque: Melanie Muñoz. Se integraron el alta, la consulta y la modificación con JWT y PostgreSQL. La colección Postman pasó 12 solicitudes y 16 verificaciones con Newman en Docker.
- Se interrumpió PostgreSQL en cinco repeticiones. El servicio recuperó HTTP 200 en las cinco sin reinicio. Se guardaron [los resultados, los CSV y los logs](experimentos/B2/resultados.md).
- Se usó Codex para implementar y revisar el código, preparar la colección, automatizar la medición con Docker y redactar la documentación.

## 10/12/2026 · Análisis de B1

- Responsable del bloque de documentación: Steven Pozo. Se preparó la comparación de las seis mediciones publicadas por Melanie Muñoz, se agregó el script que genera la tabla a partir del CSV y se documentaron los pasos de reproducción en el README.
- Se usó asistencia de IA para calcular y revisar el resumen y preparar la documentación.

## 11/12/2026 · Ejecución de B3

- Melanie Muñoz ejecutó tres pruebas con una réplica y tres con tres réplicas, con 500 solicitudes autenticadas y 20 clientes concurrentes por prueba.
- Se verificaron 3 000 respuestas HTTP 200 y el reparto del gateway entre las tres instancias. Se publicaron el gráfico y los CSV del [experimento B3](experimentos/B3/README.md).
- Se usó Codex para ajustar el script de carga, automatizar las mediciones y preparar el análisis.

## 11/12/2026 · Revisión de despliegue y reproducción

- Responsable del bloque: Steven Pozo. Se actualizó la guía para desplegar desde un clon limpio y se enlazaron los pasos de reproducción de B2 y B3 desde el README.
- Se verificaron los 21 archivos de SHA256SUMS en la revisión 542a0f3. El arranque desde un clon limpio se verificó después en el registro de validación de esta fecha.
- Se usó asistencia de IA para revisar y actualizar la documentación.

## 11/12/2026 · Verificación de arranque desde un clon limpio

- La [ejecución de Docker Compose en GitHub Actions](https://github.com/Redsito1215/pfc-aplicaciones-distribuidas-mpz/actions/runs/48818181057) construyó y levantó la revisión d85df7b en un runner Ubuntu. El registro identifica el usuario del runner, el equipo y la hora de Ecuador.
- PostgreSQL y el servicio de solicitudes alcanzaron su estado saludable. Se comprobó la respuesta de Nginx en /salud, el estado UP del servicio en /actuator/health y la respuesta de Portainer en /api/status. El trabajo finalizó correctamente y detuvo el entorno de prueba.


## 12/12/2026 · Referencias, discusión de B3 y verificación local

- Presentes: Angel Zambrano (trabajo individual).
- Se agregaron seis artículos con DOI verificado en Crossref y se pasó la bibliografía del informe a biblatex con estilo IEEE (docs/referencias-ga-sum-03.bib).
- Se agregaron al informe la sección de hipótesis previas y la discusión de B3: la hipótesis de mejora con 3 réplicas no se cumplió.
- Se levantó el sistema desde el repositorio en la máquina de Angel con docker compose up -d --build; la base, el gateway y el servicio quedaron healthy (docs/capturas/angel-compose-ps.png).
- Problema resuelto: el primer docker compose falló porque Docker Desktop no estaba iniciado.
- Se usó Claude para buscar y verificar referencias y para revisar la discusión.
