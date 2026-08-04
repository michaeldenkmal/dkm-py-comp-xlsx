#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse
import os.path
import sys
from typing import List, Tuple, Dict, Any, Set
import pandas as pd
import math

def parse_args():
    p = argparse.ArgumentParser(
        description="Vergleicht zwei Excel-Worksheets und zeigt Diff-Ergebnisse (Added/Removed/Changed)."
    )
    p.add_argument("--file1", required=True, help="Pfad zur ersten Excel-Datei")
    p.add_argument("--sheet1", required=False, default=0, help="Worksheet-Name/-Index in file1 (Default: 0)")
    p.add_argument("--file2", required=True, help="Pfad zur zweiten Excel-Datei")
    p.add_argument("--sheet2", required=False, default=0, help="Worksheet-Name/-Index in file2 (Default: 0)")
    p.add_argument("--index-cols", help="Kommagetrennte Liste von Spalten, die eine Zeile identifizieren (z.B. ID,Datum). "
                                        "Fehlt dies, wird die gesamte Zeile als Schlüssel verwendet.")
    p.add_argument("--ignore-cols", help="Kommagetrennte Liste von Spalten, die beim Vergleich ignoriert werden.")
    p.add_argument("--numeric-tol", type=float, default=0.0, help="Toleranz für numerische Vergleiche (Default: 0.0)")
    p.add_argument("--case-insensitive", action="store_true", help="Strings case-insensitive vergleichen")
    p.add_argument("--strip", action="store_true", help="Strings vor dem Vergleich trimmen")
    p.add_argument("--output-xlsx", help="Optionaler Pfad für farblich markierte Diff-Ausgabe (Excel)")
    return p.parse_args()


def load_df(path: str, sheet, ignore_cols: Set[str]) -> pd.DataFrame:
    if not os.path.exists(path):
        raise FileNotFoundError (f"load_df:Path {path} existiert nicht")
    try:
        df = pd.read_excel(path, sheet_name=sheet, dtype=object)  # alles als object, um Mischdatentypen stabil zu halten
    except Exception as e:
        raise Exception(f"{e}: bei pd.read_Excel: path={path}, sheet={sheet}")
    # Spalten-Namen normalisieren (String)
    df.columns = [str(c) for c in df.columns]
    if ignore_cols:
        df = df.drop(columns=[c for c in ignore_cols if c in df.columns], errors="ignore")
    return df

def normalize_value(v: Any, strip: bool, case_insensitive: bool):
    if pd.isna(v):
        return None
    if isinstance(v, str):
        s = v.strip() if strip else v
        return s.lower() if case_insensitive else s
    return v

def values_equal(a: Any, b: Any, tol: float, strip: bool, case_insensitive: bool) -> bool:
    a = normalize_value(a, strip, case_insensitive)
    b = normalize_value(b, strip, case_insensitive)
    if a is None and b is None:
        return True
    if a is None or b is None:
        return False
    # numerisch?
    if isinstance(a, (int, float)) or isinstance(b, (int, float)):
        try:
            af = float(a)
            bf = float(b)
            return math.isclose(af, bf, abs_tol=tol)
        except Exception:
            # Fallback auf string
            return str(a) == str(b)
    return a == b

def build_key_tuple(row: pd.Series, key_cols: List[str]) -> Tuple:
    return tuple(row.get(c) for c in key_cols)

def df_with_keys(df: pd.DataFrame, index_cols: List[str] | None) -> Tuple[pd.DataFrame, List[str]]:
    if index_cols:
        missing = [c for c in index_cols if c not in df.columns]
        if missing:
            raise ValueError(f"Index-Spalten fehlen im Worksheet: {missing}")
        key_cols = index_cols
    else:
        # gesamte Zeile als Schlüssel => wir erzeugen Hash über alle Spaltenwerte (Tuple)
        key_cols = list(df.columns)
    return df, key_cols

def main():
    args = parse_args()
    ignore_cols = set([c.strip() for c in args.ignore_cols.split(",")]) if args.ignore_cols else set()
    index_cols = [c.strip() for c in args.index_cols.split(",")] if args.index_cols else None

    df1 = load_df(args.file1, args.sheet1, ignore_cols)
    df2 = load_df(args.file2, args.sheet2, ignore_cols)

    # vereinheitlichte Spaltenmenge
    all_cols = sorted(set(df1.columns).union(df2.columns))
    df1 = df1.reindex(columns=all_cols)
    df2 = df2.reindex(columns=all_cols)

    # Key-Konfiguration
    _, key_cols1 = df_with_keys(df1, index_cols)
    _, key_cols2 = df_with_keys(df2, index_cols)
    if key_cols1 != key_cols2:
        print("Fehler: Index-/Schlüsselspalten stimmen nicht überein.", file=sys.stderr)
        sys.exit(2)
    key_cols = key_cols1

    # map von key->row
    def to_keyed(df: pd.DataFrame) -> Dict[Tuple, pd.Series]:
        keyed: Dict[Tuple, pd.Series] = {}
        for _, row in df.iterrows():
            k = build_key_tuple(row, key_cols)
            keyed[k] = row
        return keyed

    m1 = to_keyed(df1)
    m2 = to_keyed(df2)

    keys1 = set(m1.keys())
    keys2 = set(m2.keys())

    added_keys = sorted(keys2 - keys1, key=lambda k: str(k))
    removed_keys = sorted(keys1 - keys2, key=lambda k: str(k))
    common_keys = sorted(keys1 & keys2, key=lambda k: str(k))

    # Ausgabe Kopf
    print("=== DIFF: Excel Worksheets ===")
    print(f"File1: {args.file1} | Sheet1: {args.sheet1}")
    print(f"File2: {args.file2} | Sheet2: {args.sheet2}")
    print(f"Schlüsselspalten: {', '.join(key_cols)}" if args.index_cols else "Schlüssel: gesamte Zeile")
    if ignore_cols:
        print(f"Ignorierte Spalten: {', '.join(sorted(ignore_cols))}")
    print("")

    # Removed
    if removed_keys:
        print("---- Removed rows ----")
        for k in removed_keys:
            row = m1[k]
            key_repr = ", ".join(f"{col}={row[col]!r}" for col in key_cols)
            print(f"- [{key_repr}]")
        print("")
    else:
        print("Keine entfernten Zeilen.\n")

    # Added
    if added_keys:
        print("++++ Added rows ++++")
        for k in added_keys:
            row = m2[k]
            key_repr = ", ".join(f"{col}={row[col]!r}" for col in key_cols)
            print(f"+ [{key_repr}]")
        print("")
    else:
        print("Keine hinzugefügten Zeilen.\n")

    # Changed (cell-level)
    changed_records: List[Tuple[Tuple, List[Tuple[str, Any, Any]]]] = []
    for k in common_keys:
        r1 = m1[k]
        r2 = m2[k]
        diffs = []
        for c in all_cols:
            if c in key_cols:
                continue
            v1 = r1[c]
            v2 = r2[c]
            if not values_equal(v1, v2, args.numeric_tol, args.strip, args.case_insensitive):
                diffs.append((c, v1, v2))
        if diffs:
            changed_records.append((k, diffs))

    if changed_records:
        print("~~~~ Changed cells ~~~~")
        for k, diffs in changed_records:
            key_pairs = []
            # für Ausgabe die Originalwerte der Schlüssel aus File2 zeigen (beliebig – sollten identisch sein)
            r2 = m2[k]
            for col in key_cols:
                key_pairs.append(f"{col}={r2[col]!r}")
            print(f"~ [{', '.join(key_pairs)}]")
            for c, old, new in diffs:
                print(f"    {c}: {old!r}  ->  {new!r}")
        print("")
    else:
        print("Keine geänderten Zellen.\n")

    # Optionale Excel-Ausgabe
    if args.output_xlsx:
        from openpyxl import Workbook
        from openpyxl.styles import PatternFill

        wb = Workbook()
        ws_added = wb.active
        ws_added.title = "Added rows"
        ws_removed = wb.create_sheet("Removed rows")
        ws_changed = wb.create_sheet("Changed cells")

        fill_add = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")   # grün
        fill_rem = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")   # rot
        fill_chg = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")   # gelb

        # Added
        ws_added.append(all_cols)
        for k in added_keys:
            r = m2[k]
            row_vals = [r[c] if not pd.isna(r[c]) else None for c in all_cols]
            ws_added.append(row_vals)
        for row in ws_added.iter_rows(min_row=2, max_row=ws_added.max_row, min_col=1, max_col=len(all_cols)):
            for cell in row:
                cell.fill = fill_add

        # Removed
        ws_removed.append(all_cols)
        for k in removed_keys:
            r = m1[k]
            row_vals = [r[c] if not pd.isna(r[c]) else None for c in all_cols]
            ws_removed.append(row_vals)
        for row in ws_removed.iter_rows(min_row=2, max_row=ws_removed.max_row, min_col=1, max_col=len(all_cols)):
            for cell in row:
                cell.fill = fill_rem

        # Changed
        ws_changed.append(key_cols + ["Column", "Old", "New"])
        for k, diffs in changed_records:
            r2 = m2[k]
            key_vals = [r2[col] if not pd.isna(r2[col]) else None for col in key_cols]
            for c, old, new in diffs:
                ws_changed.append(key_vals + [c, None if pd.isna(old) else old, None if pd.isna(new) else new])
        for row in ws_changed.iter_rows(min_row=2, max_row=ws_changed.max_row, min_col=1, max_col=len(key_cols)+3):
            for cell in row:
                cell.fill = fill_chg

        wb.save(args.output_xlsx)
        print(f"Excel-Diff gespeichert: {args.output_xlsx}")

if __name__ == "__main__":
    main()
