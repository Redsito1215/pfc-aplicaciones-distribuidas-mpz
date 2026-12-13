# FORM-TL-02 · Diseño de microservicios

**Equipo MPZ:** 
Melanie Muñoz, Steven Pozo y Angel Zambrano.
Sistema de gestión de pre-sustentaciones.

## GA-SUM-03 · Despliegue y experimento B1

Sigue la [guía de despliegue](docs/ga-sum-03-docker.md) para configurar `.env` y levantar el sistema con Docker Compose.

Desde la raíz, con Docker Desktop activo y PowerShell 7, ejecuta:

```powershell
pwsh -File experimentos/b1.ps1 -Repeticiones 3
```

El experimento genera un CSV nuevo en `data/`. Para regenerar la tabla de la ejecución registrada, usa Python 3:

```powershell
python analysis/resumen_b1.py data/b1-d85e54d901e7.csv
```

[Resultados de B1](experimentos/B1/resultados.md) · [CSV original](data/b1-d85e54d901e7.csv)

## GA-SUM-03 · Informe final

- [Informe final PDF](docs/ga-sum-03-informe.pdf) y [fuente LaTeX](ga-sum-03.tex).
- B2, recuperación de PostgreSQL y del microservicio. [Resultados](experimentos/B2/resultados.md) y [pasos de reproducción](experimentos/B2/metodologia.md).
- B3, carga y escalado. [Pasos de reproducción y resultados](experimentos/B3/README.md).
- [PDF de entrega de una página para el SGA](docs/entrega-sga.pdf).

Desde la raíz de un clon limpio, con pdfLaTeX, Biber y una distribución
TeX Live o MiKTeX que incluya `babel-spanish`, `lmodern`, `microtype`,
`biblatex`, `biblatex-ieee`, `csquotes` y los paquetes de gráficos, tablas
e hipervínculos de la fuente, además de PGF/TikZ. Las referencias están en
`docs/referencias-ga-sum-03.bib`:

```text
pdflatex -interaction=nonstopmode -halt-on-error ga-sum-03.tex
biber ga-sum-03
pdflatex -interaction=nonstopmode -halt-on-error ga-sum-03.tex
pdflatex -interaction=nonstopmode -halt-on-error ga-sum-03.tex
```

El PDF recompilado queda en la raíz. El PDF publicado está en `docs/`.
Desde la raíz, con Git Bash o GNU Coreutils, verifica los CSV, logs,
metadatos, el gráfico y los PDF de GA-SUM-03 con `sha256sum -c SHA256SUMS`.

### Capturas disponibles

- [Proyecto Compose levantado](docs/capturas/angel-compose-ps.png).
- [Vista del despliegue en Portainer](docs/capturas/angel-portainer.png).

### Contrato y análisis

- [OpenAPI](docs/api/openapi.yaml) y [colección de Postman](docs/api/postman/collection.json).
- [CSV de B2](data/b2/) y [tabla LaTeX generada para B3](analysis/b3-tabla.tex).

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

## Video

Video de respaldo de la practica (5 a 7 minutos, con los tres integrantes): https://youtu.be/IsxWFyLvEVU
