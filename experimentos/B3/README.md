# B3 · Carga con una y tres réplicas

Se compara el servicio de Solicitudes detrás de Nginx con una y tres
réplicas en el mismo motor de Docker. Hay tres repeticiones por
configuración, con 500 GET autenticados y 20 clientes concurrentes por
repetición. La ruta es `/api/solicitudes/{id}` y se consulta el mismo
registro sintético en todas las pruebas.

## Reproducción

Configurar `.env` según el [despliegue local](../../docs/ga-sum-03-docker.md).
Con Docker en modo Linux y Node.js 22 o posterior, ejecutar desde la raíz.
Para el análisis se necesita Python y Matplotlib.

```powershell
node experimentos/B3/medir.mjs data/b3-nueva
python -m pip install matplotlib==3.10.8
python analysis/analizar_b3.py data/b3-nueva analysis/b3-nueva.png analysis/b3-nueva.tex
```

El programa inicia un proyecto Compose local con un nombre propio y
monta una configuración de Nginx que añade el registro del destino de
cada solicitud. No modifica las reglas de enrutamiento. Usa el cliente
`hey` fijado por digest y espera el estado `healthy`, seis segundos para
la caché DNS y un calentamiento de 100 solicitudes antes de cada prueba.
El orden observado fue 1–3, 3–1 y 1–3. La solicitud inicial y el
calentamiento quedan fuera de las métricas.

El rendimiento se calcula a partir de la primera salida y la última
finalización registradas en el CSV de `hey`. El p95 usa el rango más
cercano. El archivo `reparto.csv` cuenta los HTTP 200 por réplica según
Nginx y permite comprobar que se usaron todas las réplicas configuradas.

La tabla del informe se genera con este mismo script usando los CSV de `data/b3/`.

## Evidencias

- [CSV originales, resumen, reparto y entorno](../../data/b3/)
- [Comparación de rendimiento y p95](../../analysis/b3-comparacion.png)

## Resultados del 11 de diciembre de 2026

| Réplicas | Solicitudes/s (media) | p95 (media de las tres pruebas) | HTTP 200 |
|---|---:|---:|---:|
| 1 | 601,98 | 48,63 ms | 1 500 |
| 3 | 287,37 | 124,77 ms | 1 500 |

Al escalar a tres réplicas, el rendimiento cayó un 52,3 % y la latencia
p95 pasó a 2,57 veces la de una réplica. En cada prueba de tres réplicas,
cada instancia atendió de 152 a 180 solicitudes. Las seis pruebas
registraron HTTP 200 en las 3 000 solicitudes.

Los resultados quedaron fuera del aumento de rendimiento y la reducción
de p95 previstos en la [hipótesis](../../docs/hipotesis.md). La carga
duró entre 0,64 y 2,01 s por prueba y el cliente, Nginx, PostgreSQL
y las réplicas compartieron el mismo motor de Docker. Estas mediciones
describen ese entorno y esa carga. Para atribuir la diferencia a un
componente se necesitarían métricas de recursos y pruebas más largas.
