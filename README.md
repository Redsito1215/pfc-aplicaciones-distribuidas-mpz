# FORM-TL-02 · Diseño de microservicios

**Equipo MPZ:** 
Melanie Muñoz, Steven Pozo y Angel Zambrano.
Sistema de gestión de pre-sustentaciones.

## Documentos

- [Informe integrado](docs/form-tl-02.pdf).
- Diagrama C3: [draw.io editable](docs/diagramas/c4-nivel3-componentes.drawio) y [PDF](docs/diagramas/c4-nivel3-componentes.pdf).
- [Base E1 y C1/C2](docs/base-e1.md) · [Trazabilidad HU/RNF](docs/trazabilidad.md) · [ADR propuestos](docs/adr/).

Base: E1 del equipo BCCP, atribuida en el informe. Pendiente: revisión docente, retroalimentación y confirmación del repositorio de entrega.

## Compilación

Desde la raíz, con **pdfLaTeX y Biber**:

```text
pdflatex -interaction=nonstopmode -halt-on-error form-tl-02.tex
biber form-tl-02
pdflatex -interaction=nonstopmode -halt-on-error form-tl-02.tex
pdflatex -interaction=nonstopmode -halt-on-error form-tl-02.tex
```

Guardar el PDF generado en `docs/form-tl-02.pdf`. Dependencias: TeX Live o MiKTeX con `geometry`, `fontenc`, `inputenc`, `babel` (español), `lmodern`, `longtable`, `graphicx`, `hyperref`, `booktabs`, `tabularx`, `csquotes`, `biblatex` y `biblatex-ieee`. Conservar la estructura de archivos.

## Regenerar diagramas

Con Python 3.11 o superior:

```text
python -m pip install -r requirements-diagramas.txt
python scripts/generar_diagramas.py
```

Editar el modelo del generador para mantener sincronizados el `.drawio` y su PDF.
