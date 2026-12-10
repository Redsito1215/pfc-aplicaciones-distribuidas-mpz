"""Genera la tabla Markdown de B1 a partir de su CSV original."""

import argparse
import csv
from pathlib import Path
from statistics import mean


METRICAS = (
    ("Tamaño de imagen (MB)", "tamano_bytes", 1_000_000),
    ("Construcción sin caché (s)", "construccion_sin_cache_ms", 1_000),
    ("Construcción con caché (s)", "construccion_con_cache_ms", 1_000),
    ("Arranque hasta healthy (s)", "arranque_healthy_ms", 1_000),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    args = parser.parse_args()
    variantes = {"una-etapa": {}, "multietapa": {}}
    with args.csv.open(encoding="utf-8-sig", newline="") as archivo:
        for fila in csv.DictReader(archivo):
            mediciones = variantes[fila["variante"]]
            repeticion = int(fila["repeticion"])
            if repeticion in mediciones:
                parser.error(f"Repetición duplicada en {fila['variante']}: {repeticion}")
            mediciones[repeticion] = fila

    una, multi = variantes.values()
    if len(una) < 3 or una.keys() != multi.keys():
        parser.error("Se requieren al menos tres pares de repeticiones completos.")

    print("| Métrica | Una etapa | Multietapa | Reducción |")
    print("|---|---:|---:|---:|")
    for etiqueta, campo, escala in METRICAS:
        promedio_una = mean(int(fila[campo]) for fila in una.values())
        promedio_multi = mean(int(fila[campo]) for fila in multi.values())
        reduccion = (promedio_una - promedio_multi) / promedio_una * 100
        print(f"| {etiqueta} | {promedio_una / escala:.2f} | "
              f"{promedio_multi / escala:.2f} | {reduccion:.2f} % |".replace(".", ","))


if __name__ == "__main__":
    main()
