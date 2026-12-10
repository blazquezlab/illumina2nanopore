#!/usr/bin/env python
"""
Combina dos tablas de featureCounts (dup y dedup) en una tabla traspuesta:

  - Genes en columnas: cada gen tiene dos columnas, una dup y otra dedup.
  - Primeras filas: Geneid, Chr, Start, End, Strand, Length y Counts (dup/dedup).
  - Después, una fila por cada muestra (Fig5_brains_HD...) con las counts.

Uso:
  python transpose_counts.py dup.txt dedup.txt -o salida.tsv
  python transpose_counts.py dup.txt dedup.txt -o salida.tsv --header-names
      (--header-names añade una cabecera única tipo hHTT_PA1_dup / hHTT_PA1_dedup,
       útil para cargar luego en R/pandas)
"""
import argparse
import sys

import pandas as pd

ANNOT_COLS = ["Geneid", "Chr", "Start", "End", "Strand", "Length"]


def read_counts(path):
    # comment="#" ignora la primera línea de comando que escribe featureCounts
    df = pd.read_csv(path, sep="\t", comment="#", dtype=str)
    missing = [c for c in ANNOT_COLS if c not in df.columns]
    if missing:
        sys.exit(f"ERROR: faltan columnas {missing} en {path}")
    if df["Geneid"].duplicated().any():
        sys.exit(f"ERROR: hay Geneid duplicados en {path}")
    return df.set_index("Geneid", drop=False)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dup", help="tabla de counts con duplicados")
    ap.add_argument("dedup", help="tabla de counts deduplicada")
    ap.add_argument("-o", "--output", default="counts_transposed.tsv")
    ap.add_argument("--header-names", action="store_true",
                    help="añadir cabecera con nombres únicos gen_dup / gen_dedup")
    args = ap.parse_args()

    dup = read_counts(args.dup)
    dedup = read_counts(args.dedup)

    # Comprobaciones: mismos genes y mismas muestras
    genes = list(dup.index)
    if set(genes) != set(dedup.index):
        only_dup = set(genes) - set(dedup.index)
        only_dedup = set(dedup.index) - set(genes)
        sys.exit(f"ERROR: los genes no coinciden.\n  solo en dup: {sorted(only_dup)}\n"
                 f"  solo en dedup: {sorted(only_dedup)}")
    samples = [c for c in dup.columns if c not in ANNOT_COLS]
    samples_dedup = [c for c in dedup.columns if c not in ANNOT_COLS]
    if set(samples) != set(samples_dedup):
        sys.exit("ERROR: las muestras no coinciden entre dup y dedup:\n"
                 f"  solo en dup: {sorted(set(samples) - set(samples_dedup))}\n"
                 f"  solo en dedup: {sorted(set(samples_dedup) - set(samples))}")

    # Avisar si la anotación difiere entre archivos (se usa la de dup)
    diff = (dup.loc[genes, ANNOT_COLS[1:]] != dedup.loc[genes, ANNOT_COLS[1:]]).any(axis=1)
    if diff.any():
        print(f"AVISO: anotación distinta en dup/dedup para {list(diff[diff].index)}; "
              "se usa la del archivo dup.", file=sys.stderr)

    # Construir columnas: gen1_dup, gen1_dedup, gen2_dup, ...
    columns = {}
    for g in genes:
        for label, df in (("dup", dup), ("dedup", dedup)):
            col = [label] + [dup.at[g, c] for c in ANNOT_COLS] + \
                  [df.at[g, s] for s in samples]
            columns[f"{g}_{label}"] = col

    row_names = ["Counts"] + ANNOT_COLS + samples
    out = pd.DataFrame(columns, index=row_names)
    out.index.name = "Field"

    out.to_csv(args.output, sep="\t", header=args.header_names)
    print(f"Done {args.output}: {len(samples)} muestras x {len(genes)} genes "
          f"({out.shape[1]} columnas de counts)", file=sys.stderr)


if __name__ == "__main__":
    main()
