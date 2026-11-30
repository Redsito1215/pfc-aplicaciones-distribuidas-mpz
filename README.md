# FORM-TL-02 · Diseño de microservicios · Equipo MPZ

Sistema de gestión de pre-sustentaciones. Integrantes: Melanie Muñoz, Steven Pozo y Angel Zambrano.

## Entregables

- [Informe integrado](docs/form-tl-02.pdf): servicios, decisiones y plantilla de retroalimentación.
- [C3 editable en draw.io](docs/diagramas/c4-nivel3-componentes.drawio): seis pestañas, una general y una por microservicio.
- [Exportación PDF del diagrama](docs/diagramas/c4-nivel3-componentes.pdf).
- [Base autorizada y C1/C2](docs/base-e1.md), [matriz HU/RNF](docs/trazabilidad.md) y [ADR propuestos](docs/adr/).

La base autorizada por Melanie está en `reyshadow0/isr701-pfc` (equipo BCCP, con participación de Steven). Se atribuye expresamente. Aquí se propone su descomposición C3 para MPZ; no se presentan sus diagramas ni pruebas como trabajo propio de MPZ.

**Estado:** propuesta para revisión del equipo y del docente. La tabla de Angel está vacía porque aún no se han registrado observaciones reales del docente. Falta realizar/confirmar el design review de diez minutos, aplicar su retroalimentación y confirmar la ubicación de entrega, pues la consigna pide el mismo repositorio de E1. No se acredita una revisión con el docente mediante preguntas inventadas.

## Compilar el informe

Compilador: **pdfLaTeX**. Archivo principal: **`form-tl-02.tex` en la raíz**.

```text
pdflatex -interaction=nonstopmode -halt-on-error form-tl-02.tex
biber form-tl-02
pdflatex -interaction=nonstopmode -halt-on-error form-tl-02.tex
pdflatex -interaction=nonstopmode -halt-on-error form-tl-02.tex
```

Mover el PDF resultante a `docs/form-tl-02.pdf` para actualizar el entregable. Bibliografía IEEE con `biblatex` y Biber, en `docs/referencias.bib`; la atribución de E1 se presenta aparte. Dependencias: TeX Live o MiKTeX con `geometry`, `fontenc`, `inputenc`, `babel` (español), `lmodern`, `longtable`, `graphicx`, `hyperref`, `booktabs`, `tabularx`, `csquotes`, `biblatex`, `biblatex-ieee` y Biber. Conservar los `.tex` individuales en la raíz.

El PDF anterior `form-tl-02-steven.pdf` y sus fuentes se mantienen como aporte histórico de Steven; el documento integrado es `docs/form-tl-02.pdf`.

## Regenerar diagrama editable y PDF

Python 3.11 o superior:

```text
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-diagramas.txt
.venv\Scripts\python.exe scripts/generar_diagramas.py
```

En Linux/macOS usar `.venv/bin/python`. El generador usa un modelo común para el `.drawio` y su PDF; el PDF no es una captura de la aplicación draw.io. Ambos se guardan en `docs/diagramas/`. Para cambios permanentes editar el modelo del generador y regenerar; una modificación manual en draw.io debe exportarse también y reflejarse en el modelo para evitar divergencias.

## Revisión del equipo

1. Abrir las seis pestañas del diagrama; verificar responsabilidad, componentes y base exclusiva por servicio.
2. Revisar ADR-003 (outbox/inbox) y ADR-004 (autorización vigente). Ambos son propuestas, no decisiones aceptadas por el docente.
3. Definir el nuevo contrato `ConsultarAsignacion` y los destinatarios mínimos de los eventos antes de implementar.
4. Preparar respuestas a las preguntas del informe y registrar observaciones reales en la tabla de Angel.

El apoyo de Codex en el diseño, generación de diagramas y redacción queda declarado en el informe. Las publicaciones de Melanie en este repositorio deben usar la cuenta **Melanirr**.
