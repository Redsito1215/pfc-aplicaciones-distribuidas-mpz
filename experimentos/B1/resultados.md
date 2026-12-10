# B1 · Efecto del Dockerfile multietapa

Se comparó el servicio de solicitudes de MPZ en dos imágenes, con tres repeticiones por variante. La construcción sin caché se midió con `--no-cache`. Para la construcción con caché, el script cambió una línea de comentario en una copia temporal del código. El arranque se midió desde el inicio del contenedor hasta que Docker lo reportó como saludable, con PostgreSQL previamente disponible.

Los siguientes promedios se generaron con [el script de análisis](../../analysis/resumen_b1.py) a partir del [CSV original](../../data/b1-d85e54d901e7.csv).

| Métrica | Una etapa | Multietapa | Reducción |
|---|---:|---:|---:|
| Tamaño de imagen (MB) | 1128,06 | 356,59 | 68,39 % |
| Construcción sin caché (s) | 91,29 | 73,46 | 19,52 % |
| Construcción con caché (s) | 36,85 | 19,64 | 46,70 % |
| Arranque hasta healthy (s) | 17,13 | 16,95 | 1,05 % |

La reducción de tamaño superó el 50 % esperado. La construcción con caché fue más rápida en ambas variantes que sus respectivas construcciones sin caché. La multietapa también obtuvo un promedio menor sin caché en esta ejecución. El arranque fue similar, con una diferencia media de 0,18 s. Con tres repeticiones, la variación observada en la compilación y el intervalo de la comprobación de salud limitan las conclusiones sobre el tiempo. Para el despliegue se conserva la imagen multietapa por su menor tamaño.

Steven Pozo preparó el despliegue y el script de medición. Melanie Muñoz corrigió el paso de arranque del script, ejecutó el experimento y publicó el CSV.
