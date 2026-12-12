import csv
import math
import sys
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from statistics import mean

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def leer_csv(ruta):
    with ruta.open(encoding="utf-8-sig", newline="") as archivo:
        return list(csv.DictReader(archivo))


def medir(ruta, replicas, repeticion):
    filas = leer_csv(ruta)
    codigos = Counter(int(fila["status-code"]) for fila in filas)
    if codigos != {200: 500}:
        raise ValueError(f"{ruta.name}: se esperaban 500 respuestas HTTP 200, se obtuvo {dict(codigos)}")
    duraciones = [float(fila["response-time"]) for fila in filas]
    inicios = [float(fila["offset"]) for fila in filas]
    if not all(math.isfinite(valor) for valor in duraciones + inicios) or min(duraciones) <= 0:
        raise ValueError(f"Tiempos inválidos en {ruta.name}")
    tramo = max(i + d for i, d in zip(inicios, duraciones)) - min(inicios)
    ordenadas = sorted(duraciones)
    return {
        "replicas": replicas,
        "repeticion": repeticion,
        "solicitudes": len(filas),
        "concurrencia": 20,
        "duracion_s": round(tramo, 6),
        "solicitudes_s": round(len(filas) / tramo, 3),
        "media_ms": round(1000 * mean(duraciones), 3),
        "p50_ms": round(1000 * ordenadas[math.ceil(0.50 * len(filas)) - 1], 3),
        "p95_ms": round(1000 * ordenadas[math.ceil(0.95 * len(filas)) - 1], 3),
        "p99_ms": round(1000 * ordenadas[math.ceil(0.99 * len(filas)) - 1], 3),
        "http_200": codigos[200],
    }


def revisar_reparto(carpeta, pruebas):
    reparto = leer_csv(carpeta / "reparto.csv")
    for prueba in pruebas:
        replicas = prueba["replicas"]
        repeticion = prueba["repeticion"]
        filas = [fila for fila in reparto
                 if int(fila["replicas"]) == replicas and int(fila["repeticion"]) == repeticion]
        exitos = [int(fila["http_200"]) for fila in filas]
        if (len(filas) != replicas or len({fila["instancia"] for fila in filas}) != replicas
                or not all(exitos) or sum(exitos) != prueba["solicitudes"]):
            raise ValueError(f"Reparto inválido para {replicas} réplica(s), repetición {repeticion}")


def graficar(pruebas, destino):
    colores = {1: "#28608e", 3: "#258268"}
    figura, ejes = plt.subplots(1, 2, figsize=(9.4, 3.9), layout="constrained")
    figura.suptitle("B3 · 500 solicitudes por prueba, 20 clientes simultáneos",
                    fontsize=14, fontweight="bold", color="#172638")
    for eje, metrica, unidad in zip(ejes, ("solicitudes_s", "p95_ms"), ("Solicitudes por segundo", "Latencia p95 (ms)")):
        for replicas in (1, 3):
            medidas = [prueba for prueba in pruebas if prueba["replicas"] == replicas]
            etiqueta = "1 réplica" if replicas == 1 else "3 réplicas"
            eje.plot([v["repeticion"] for v in medidas], [v[metrica] for v in medidas],
                     marker="o", linewidth=2, label=etiqueta, color=colores[replicas])
        eje.set(xlabel="Repetición", ylabel=unidad, xticks=[1, 2, 3], ylim=(0, None))
        eje.grid(axis="y", color="#dbe3ed")
        eje.set_axisbelow(True)
        eje.spines[["top", "right"]].set_visible(False)
        eje.legend(frameon=False)
    figura.savefig(destino, dpi=180)
    plt.close(figura)


def escribir_tabla(pruebas, destino):
    def decimal(valor):
        return format(Decimal(str(valor)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP), "f").replace(".", ",")

    grupos = {replicas: [p for p in pruebas if p["replicas"] == replicas]
              for replicas in (1, 3)}
    lineas = [
        r"% Generada por analysis/analizar_b3.py",
        r"\begin{tabular}{@{}rr|rr|rr@{}}",
        r"\toprule",
        r"& & \multicolumn{2}{c|}{1 réplica} & \multicolumn{2}{c}{3 réplicas} \\",
        r"Prueba & Peticiones por variante & sol/s & p95 (ms) & sol/s & p95 (ms) \\",
        r"\midrule",
    ]
    for una, tres in zip(grupos[1], grupos[3], strict=True):
        lineas.append(" & ".join([
            str(una["repeticion"]), str(una["solicitudes"]),
            *(decimal(p[metrica]) for p in (una, tres)
              for metrica in ("solicitudes_s", "p95_ms")),
        ]) + r" \\")
    lineas += [
        r"\midrule",
        " & ".join(["Media", str(mean(p["solicitudes"] for p in grupos[1])),
                    *(decimal(mean(p[metrica] for p in grupos[replicas]))
                      for replicas in (1, 3) for metrica in ("solicitudes_s", "p95_ms"))]) + r" \\",
        r"\bottomrule",
        r"\end{tabular}",
    ]
    destino.write_text("\n".join(lineas) + "\n", encoding="utf-8", newline="\n")



def main():
    if len(sys.argv) not in (3, 4):
        raise SystemExit("Uso: python analysis/analizar_b3.py DIRECTORIO_DATOS GRAFICO.png [TABLA.tex]")
    carpeta, grafico = map(Path, sys.argv[1:3])
    pruebas = [medir(carpeta / f"b3_replicas{replicas}_rep{repeticion}.csv", replicas, repeticion)
               for replicas in (1, 3) for repeticion in (1, 2, 3)]
    revisar_reparto(carpeta, pruebas)
    with (carpeta / "resumen.csv").open("w", encoding="utf-8", newline="") as archivo:
        escritor = csv.DictWriter(archivo, pruebas[0].keys(), lineterminator="\n")
        escritor.writeheader()
        escritor.writerows(pruebas)
    graficar(pruebas, grafico)
    if len(sys.argv) == 4:
        escribir_tabla(pruebas, Path(sys.argv[3]))
    for replicas in (1, 3):
        medidas = [prueba for prueba in pruebas if prueba["replicas"] == replicas]
        print(f"{replicas} replicas: {mean(p['solicitudes_s'] for p in medidas):.3f} sol/s, "
              f"p95 medio {mean(p['p95_ms'] for p in medidas):.3f} ms")


if __name__ == "__main__":
    main()
